"""Custody ledger of the fianza receipt — append-only."""

import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .lookups import person_display, user_names
from .models import CustodyEvent
from .schemas import CustodyEventOut


async def get_current_holders(
    db: AsyncSession, original_ids: list[uuid.UUID]
) -> dict[uuid.UUID, str | None]:
    if not original_ids:
        return {}
    rows = (
        await db.execute(
            select(
                CustodyEvent.original_document_id,
                CustodyEvent.holder_user_id,
                CustodyEvent.holder_label,
            )
            .where(CustodyEvent.original_document_id.in_(original_ids))
            .distinct(CustodyEvent.original_document_id)
            .order_by(CustodyEvent.original_document_id, CustodyEvent.occurred_at.desc())
        )
    ).all()
    names = await user_names(db, [r.holder_user_id for r in rows if r.holder_user_id])
    return {
        r.original_document_id: person_display(names, r.holder_user_id, r.holder_label)
        for r in rows
    }


async def build_custody_events(
    db: AsyncSession, events: list[CustodyEvent]
) -> list[CustodyEventOut]:
    holder_ids = [e.holder_user_id for e in events if e.holder_user_id]
    names = await user_names(db, holder_ids + [e.recorded_by for e in events])
    return [
        CustodyEventOut(
            id=e.id,
            holder_user_id=e.holder_user_id,
            holder_label=e.holder_label,
            holder_display=person_display(names, e.holder_user_id, e.holder_label) or "—",
            occurred_at=e.occurred_at,
            recorded_by=e.recorded_by,
            recorded_by_name=names.get(e.recorded_by),
            note=e.note,
            created_at=e.created_at,
        )
        for e in events
    ]


async def add_custody_event(
    db: AsyncSession,
    *,
    original_id: uuid.UUID,
    holder_user_id: uuid.UUID | None,
    holder_label: str | None,
    occurred_at: datetime,
    recorded_by: uuid.UUID,
    note: str | None,
) -> CustodyEvent:
    event = CustodyEvent(
        original_document_id=original_id,
        holder_user_id=holder_user_id,
        holder_label=holder_label,
        occurred_at=occurred_at,
        recorded_by=recorded_by,
        note=note,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


async def list_custody_events(
    db: AsyncSession, original_id: uuid.UUID
) -> list[CustodyEvent]:
    result = await db.execute(
        select(CustodyEvent)
        .where(CustodyEvent.original_document_id == original_id)
        .order_by(CustodyEvent.occurred_at.desc(), CustodyEvent.created_at.desc())
    )
    return list(result.scalars().all())
