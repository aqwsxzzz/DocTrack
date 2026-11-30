import uuid
from datetime import UTC, date, datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth.dependencies import get_current_user, require_admin
from ..auth.models import User
from ..client import service as client_service
from ..client.access import require_client_access
from ..client.models import AccessLevel
from ..database import get_db
from ..storage import StorageBackend, get_storage
from . import custody_service, service
from .dependencies import accessible_original, editable_original
from .models import FianzaStage, OriginalDocument, TenderType
from .schemas import (
    CustodyEventCreate,
    CustodyEventOut,
    OriginalListResponse,
    OriginalOut,
)
from .uploads import maybe_upload

router = APIRouter(tags=["vault"])

@router.post(
    "/clients/{client_id}/originals",
    response_model=OriginalOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_original(
    client_id: uuid.UUID,
    tender_type: TenderType = Form(...),
    tender_number: str = Form(..., min_length=1, max_length=255),
    description: str = Form(..., min_length=1, max_length=10_000),
    external_owner_id: uuid.UUID | None = Form(default=None),
    contract_expiration_date: date | None = Form(default=None),
    file: UploadFile | None = File(default=None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    storage: StorageBackend = Depends(get_storage),
) -> OriginalOut:
    await require_client_access(client_id, current_user, db, AccessLevel.edit)
    if external_owner_id is not None and await client_service.get_client(db, external_owner_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="External owner not found")
    file_ref = await maybe_upload(file, storage)
    doc = await service.create_original(
        db,
        client_id=client_id,
        tender_type=tender_type,
        tender_number=tender_number,
        description=description,
        external_owner_id=external_owner_id,
        contract_expiration_date=contract_expiration_date,
        created_by=current_user.id,
        file_ref=file_ref,
    )
    return (await service.build_originals(db, [doc]))[0]


@router.get("/clients/{client_id}/originals", response_model=OriginalListResponse)
async def list_originals(
    client_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> OriginalListResponse:
    await require_client_access(client_id, current_user, db)
    items, total = await service.list_originals(db, client_id, limit=limit, offset=offset)
    return OriginalListResponse(items=await service.build_originals(db, items), total=total)


@router.get("/originals", response_model=OriginalListResponse)
async def list_all_originals(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    client_id: uuid.UUID | None = Query(default=None),
    stage: FianzaStage | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> OriginalListResponse:
    items, total = await service.list_all_originals(
        db, current_user, client_id=client_id, stage=stage, limit=limit, offset=offset
    )
    return OriginalListResponse(items=await service.build_originals(db, items), total=total)


@router.get("/originals/{original_id}", response_model=OriginalOut)
async def get_original(
    doc: OriginalDocument = Depends(accessible_original),
    db: AsyncSession = Depends(get_db),
) -> OriginalOut:
    return (await service.build_originals(db, [doc]))[0]


@router.get("/originals/{original_id}/download")
async def download_backup(
    doc: OriginalDocument = Depends(accessible_original),
    storage: StorageBackend = Depends(get_storage),
) -> dict[str, str]:
    if doc.file is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No backup file")
    url = await storage.download_url(doc.file.object_key, filename=doc.file.filename)
    return {"url": url}


@router.delete("/originals/{original_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_original(
    original_id: uuid.UUID,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
    storage: StorageBackend = Depends(get_storage),
) -> None:
    doc = await service.get_original(db, original_id)
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original not found")
    await service.delete_original(db, storage, doc)


@router.get("/originals/{original_id}/custody", response_model=list[CustodyEventOut])
async def list_custody(
    doc: OriginalDocument = Depends(accessible_original),
    db: AsyncSession = Depends(get_db),
) -> list[CustodyEventOut]:
    events = await custody_service.list_custody_events(db, doc.id)
    return await custody_service.build_custody_events(db, events)


@router.post(
    "/originals/{original_id}/custody",
    response_model=list[CustodyEventOut],
    status_code=status.HTTP_201_CREATED,
)
async def add_custody(
    data: CustodyEventCreate,
    doc: OriginalDocument = Depends(editable_original),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[CustodyEventOut]:
    if data.holder_user_id is not None and await db.get(User, data.holder_user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Holder user not found")
    await custody_service.add_custody_event(
        db,
        original_id=doc.id,
        holder_user_id=data.holder_user_id,
        holder_label=data.holder_label.strip() if data.holder_label else None,
        occurred_at=data.occurred_at or datetime.now(UTC),
        recorded_by=current_user.id,
        note=data.note,
    )
    events = await custody_service.list_custody_events(db, doc.id)
    return await custody_service.build_custody_events(db, events)
