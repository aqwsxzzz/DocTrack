import uuid
from datetime import UTC, date, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.models import User
from ..client.service import visible_client_ids_query
from ..library.models import StoredFile
from ..storage import StorageBackend, StoredFileRef
from .custody_service import get_current_holders
from .lookups import client_names
from .models import (
    FianzaStage,
    OriginalDocument,
    OriginalStageEvent,
    TenderType,
)
from .schemas import OriginalOut
from .stages_service import StageSummary, stage_summaries


def _to_original_out(
    doc: OriginalDocument, names: dict[uuid.UUID, str], extras: tuple[str | None, StageSummary]
) -> OriginalOut:
    current_holder, summary = extras
    return OriginalOut(
        id=doc.id,
        client_id=doc.client_id,
        client_name=names.get(doc.client_id),
        external_owner_id=doc.external_owner_id,
        external_owner_name=names.get(doc.external_owner_id) if doc.external_owner_id else None,
        tender_type=doc.tender_type,
        tender_number=doc.tender_number,
        contract_expiration_date=doc.contract_expiration_date,
        description=doc.description,
        stage=doc.stage,
        stage_changed_at=summary.changed_at,
        delivered_by=summary.delivered_by,
        receipt_event_id=summary.receipt_event_id,
        has_backup=doc.file_id is not None,
        filename=doc.file.filename if doc.file else None,
        current_holder=current_holder,
        created_by=doc.created_by,
        created_at=doc.created_at,
    )


async def build_originals(db: AsyncSession, docs: list[OriginalDocument]) -> list[OriginalOut]:
    ids = [d.id for d in docs]
    holders = await get_current_holders(db, ids)
    summaries = await stage_summaries(db, ids)
    names = await client_names(
        db, [d.client_id for d in docs] + [d.external_owner_id for d in docs]
    )
    return [
        _to_original_out(d, names, (holders.get(d.id), summaries.get(d.id, StageSummary())))
        for d in docs
    ]


async def create_original(
    db: AsyncSession,
    *,
    client_id: uuid.UUID,
    tender_type: TenderType,
    tender_number: str,
    description: str,
    external_owner_id: uuid.UUID | None,
    contract_expiration_date: date | None,
    created_by: uuid.UUID,
    file_ref: StoredFileRef | None,
) -> OriginalDocument:
    file_id: uuid.UUID | None = None
    if file_ref is not None:
        stored = StoredFile(
            object_key=file_ref.object_key,
            filename=file_ref.filename,
            content_type=file_ref.content_type,
            size=file_ref.size,
        )
        db.add(stored)
        await db.flush()
        file_id = stored.id
    doc = OriginalDocument(
        client_id=client_id,
        external_owner_id=external_owner_id,
        tender_type=tender_type,
        tender_number=tender_number,
        contract_expiration_date=contract_expiration_date,
        description=description,
        file_id=file_id,
        created_by=created_by,
    )
    db.add(doc)
    await db.flush()
    db.add(
        OriginalStageEvent(
            original_document_id=doc.id,
            stage=FianzaStage.recibida,
            occurred_at=datetime.now(UTC),
            recorded_by=created_by,
        )
    )
    await db.commit()
    await db.refresh(doc)
    return doc


async def list_originals(
    db: AsyncSession, client_id: uuid.UUID, *, limit: int, offset: int
) -> tuple[list[OriginalDocument], int]:
    base = select(OriginalDocument).where(OriginalDocument.client_id == client_id)
    total = await db.scalar(select(func.count()).select_from(base.subquery())) or 0
    result = await db.execute(
        base.order_by(OriginalDocument.created_at.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().unique().all()), total


async def list_all_originals(
    db: AsyncSession,
    user: User,
    *,
    client_id: uuid.UUID | None,
    stage: FianzaStage | None,
    limit: int,
    offset: int,
) -> tuple[list[OriginalDocument], int]:
    base = select(OriginalDocument).where(
        OriginalDocument.client_id.in_(visible_client_ids_query(user))
    )
    if client_id is not None:
        base = base.where(OriginalDocument.client_id == client_id)
    if stage is not None:
        base = base.where(OriginalDocument.stage == stage)
    total = await db.scalar(select(func.count()).select_from(base.subquery())) or 0
    result = await db.execute(
        base.order_by(OriginalDocument.created_at.desc()).limit(limit).offset(offset)
    )
    return list(result.scalars().unique().all()), total


async def get_original(
    db: AsyncSession, original_id: uuid.UUID
) -> OriginalDocument | None:
    return await db.get(OriginalDocument, original_id)


async def delete_original(
    db: AsyncSession, storage: StorageBackend, doc: OriginalDocument
) -> None:
    """Delete the original with its stage history and every file it owns."""
    files = await _owned_files(db, doc)
    await db.delete(doc)
    await db.flush()  # cascades stage events, freeing their stored_files rows
    for stored in files:
        await db.delete(stored)
    await db.commit()
    for stored in files:
        await storage.delete(stored.object_key)


async def _owned_files(db: AsyncSession, doc: OriginalDocument) -> list[StoredFile]:
    event_file_ids = select(OriginalStageEvent.file_id).where(
        OriginalStageEvent.original_document_id == doc.id,
        OriginalStageEvent.file_id.is_not(None),
    )
    result = await db.scalars(select(StoredFile).where(StoredFile.id.in_(event_file_ids)))
    files = list(result.all())
    return [doc.file, *files] if doc.file is not None else files
