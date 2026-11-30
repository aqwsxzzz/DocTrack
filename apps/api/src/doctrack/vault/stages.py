import uuid
from dataclasses import replace
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.dependencies import get_current_user
from ..auth.models import User
from ..database import get_db
from ..storage import StorageBackend, get_storage
from . import service, stages_service
from .dependencies import accessible_original, editable_original
from .models import FianzaStage, OriginalDocument
from .schemas import OriginalOut, StageEventOut
from .stages_service import Person, StageChange, StageTransitionError
from .uploads import maybe_upload

router = APIRouter(tags=["vault"])


async def _person(db: AsyncSession, user_id: uuid.UUID | None, label: str | None) -> Person:
    if user_id is not None and await db.get(User, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return Person(user_id=user_id, label=(label or "").strip() or None)


@router.get("/originals/{original_id}/stages", response_model=list[StageEventOut])
async def list_stages(
    doc: OriginalDocument = Depends(accessible_original),
    db: AsyncSession = Depends(get_db),
) -> list[StageEventOut]:
    events = await stages_service.list_stage_events(db, doc.id)
    return await stages_service.build_stage_events(db, events)


@router.post(
    "/originals/{original_id}/stages",
    response_model=OriginalOut,
    status_code=status.HTTP_201_CREATED,
)
async def advance_stage(
    stage: FianzaStage = Form(...),
    occurred_at: datetime | None = Form(default=None),
    note: str | None = Form(default=None, max_length=10_000),
    performed_by_user_id: uuid.UUID | None = Form(default=None),
    performed_by_label: str | None = Form(default=None, max_length=255),
    receipt_holder_user_id: uuid.UUID | None = Form(default=None),
    receipt_holder_label: str | None = Form(default=None, max_length=255),
    file: UploadFile | None = File(default=None),
    doc: OriginalDocument = Depends(editable_original),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    storage: StorageBackend = Depends(get_storage),
) -> OriginalOut:
    """Move the original to a later stage. `entregada` needs who delivered it."""
    change = StageChange(
        stage=stage,
        occurred_at=occurred_at or datetime.now(UTC),
        recorded_by=current_user.id,
        performed_by=await _person(db, performed_by_user_id, performed_by_label),
        receipt_holder=await _person(db, receipt_holder_user_id, receipt_holder_label),
        note=(note or "").strip() or None,
        file_ref=None,
    )
    try:
        await stages_service.check_transition(db, doc, change)
    except StageTransitionError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    file_ref = await maybe_upload(file, storage)
    try:
        await stages_service.advance_stage(db, doc, replace(change, file_ref=file_ref))
    except StageTransitionError as exc:  # lost a race with a concurrent change
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return (await service.build_originals(db, [doc]))[0]


@router.get("/originals/{original_id}/stages/{event_id}/download")
async def download_stage_file(
    event_id: uuid.UUID,
    doc: OriginalDocument = Depends(accessible_original),
    db: AsyncSession = Depends(get_db),
    storage: StorageBackend = Depends(get_storage),
) -> dict[str, str]:
    event = await stages_service.get_stage_event(db, doc.id, event_id)
    if event is None or event.file is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No file")
    url = await storage.download_url(event.file.object_key, filename=event.file.filename)
    return {"url": url}
