"""Fianza lifecycle: moving an original through its stages, and reading the history."""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..library.models import StoredFile
from ..storage import StoredFileRef
from .lookups import person_display, user_names
from .models import CustodyEvent, FianzaStage, OriginalDocument, OriginalStageEvent
from .schemas import StageEventOut


class StageTransitionError(ValueError):
    """The requested stage change is not allowed."""


@dataclass(frozen=True)
class Person:
    """Someone in the real world: an app user, or just a typed name."""

    user_id: uuid.UUID | None = None
    label: str | None = None

    @property
    def is_empty(self) -> bool:
        return self.user_id is None and not self.label


@dataclass(frozen=True)
class StageChange:
    stage: FianzaStage
    occurred_at: datetime
    recorded_by: uuid.UUID
    performed_by: Person
    receipt_holder: Person
    note: str | None
    file_ref: StoredFileRef | None


@dataclass(frozen=True)
class StageSummary:
    changed_at: datetime | None = None
    delivered_by: str | None = None
    receipt_event_id: uuid.UUID | None = None


# Tolerates small clock differences between the browser and the server.
_FUTURE_SKEW = timedelta(minutes=5)


async def check_transition(db: AsyncSession, doc: OriginalDocument, change: StageChange) -> None:
    """Forward-only, dated in order and not in the future; delivery needs who delivered."""
    if change.stage.position <= doc.stage.position:
        raise StageTransitionError("La etapa solo puede avanzar")
    if change.stage is FianzaStage.entregada and change.performed_by.is_empty:
        raise StageTransitionError("Indicá quién entregó la fianza")
    if change.occurred_at > datetime.now(UTC) + _FUTURE_SKEW:
        raise StageTransitionError("La fecha no puede ser futura")
    last_at = await db.scalar(
        select(func.max(OriginalStageEvent.occurred_at)).where(
            OriginalStageEvent.original_document_id == doc.id
        )
    )
    if last_at is not None and change.occurred_at < last_at:
        raise StageTransitionError("La fecha no puede ser anterior a la etapa previa")


async def advance_stage(db: AsyncSession, doc: OriginalDocument, change: StageChange) -> None:
    """Log the step, move the original to it and, on delivery, record who keeps the receipt."""
    await check_transition(db, doc, change)
    file_id = await _store_file(db, change.file_ref)
    db.add(
        OriginalStageEvent(
            original_document_id=doc.id,
            stage=change.stage,
            performed_by_user_id=change.performed_by.user_id,
            performed_by_label=change.performed_by.label,
            occurred_at=change.occurred_at,
            recorded_by=change.recorded_by,
            note=change.note,
            file_id=file_id,
        )
    )
    doc.stage = change.stage
    if change.stage is FianzaStage.entregada:
        holder = change.performed_by if change.receipt_holder.is_empty else change.receipt_holder
        db.add(
            CustodyEvent(
                original_document_id=doc.id,
                holder_user_id=holder.user_id,
                holder_label=holder.label,
                occurred_at=change.occurred_at,
                recorded_by=change.recorded_by,
                note="Recibo de entrega",
            )
        )
    await db.commit()


async def _store_file(db: AsyncSession, ref: StoredFileRef | None) -> uuid.UUID | None:
    if ref is None:
        return None
    stored = StoredFile(
        object_key=ref.object_key,
        filename=ref.filename,
        content_type=ref.content_type,
        size=ref.size,
    )
    db.add(stored)
    await db.flush()
    return stored.id


async def list_stage_events(db: AsyncSession, original_id: uuid.UUID) -> list[OriginalStageEvent]:
    result = await db.scalars(
        select(OriginalStageEvent)
        .where(OriginalStageEvent.original_document_id == original_id)
        .order_by(OriginalStageEvent.occurred_at.desc(), OriginalStageEvent.created_at.desc())
    )
    return list(result.unique().all())


async def get_stage_event(
    db: AsyncSession, original_id: uuid.UUID, event_id: uuid.UUID
) -> OriginalStageEvent | None:
    event = await db.get(OriginalStageEvent, event_id)
    if event is None or event.original_document_id != original_id:
        return None
    return event


async def build_stage_events(
    db: AsyncSession, events: list[OriginalStageEvent]
) -> list[StageEventOut]:
    names = await user_names(
        db, [e.performed_by_user_id for e in events] + [e.recorded_by for e in events]
    )
    return [
        StageEventOut(
            id=e.id,
            stage=e.stage,
            performed_by_user_id=e.performed_by_user_id,
            performed_by_label=e.performed_by_label,
            performed_by_display=person_display(
                names, e.performed_by_user_id, e.performed_by_label
            ),
            occurred_at=e.occurred_at,
            recorded_by=e.recorded_by,
            recorded_by_name=names.get(e.recorded_by),
            note=e.note,
            filename=e.file.filename if e.file else None,
            created_at=e.created_at,
        )
        for e in events
    ]


async def stage_summaries(
    db: AsyncSession, original_ids: list[uuid.UUID]
) -> dict[uuid.UUID, StageSummary]:
    """Per original: when the stage last changed, who delivered it, where the receipt is."""
    if not original_ids:
        return {}
    events = list(
        (
            await db.scalars(
                select(OriginalStageEvent)
                .where(OriginalStageEvent.original_document_id.in_(original_ids))
                .order_by(OriginalStageEvent.occurred_at)
            )
        )
        .unique()
        .all()
    )
    names = await user_names(db, [e.performed_by_user_id for e in events])
    summaries: dict[uuid.UUID, StageSummary] = {}
    for e in events:
        prev = summaries.get(e.original_document_id, StageSummary())
        delivery = e.stage is FianzaStage.entregada
        summaries[e.original_document_id] = StageSummary(
            changed_at=e.occurred_at,
            delivered_by=(
                person_display(names, e.performed_by_user_id, e.performed_by_label)
                if delivery
                else prev.delivered_by
            ),
            receipt_event_id=e.id if delivery and e.file_id else prev.receipt_event_id,
        )
    return summaries
