from fastapi import HTTPException, UploadFile, status

from ..config import settings
from ..storage import StorageBackend, StoredFileRef

MAX_FILE_BYTES = 25 * 1024 * 1024


async def maybe_upload(
    file: UploadFile | None, storage: StorageBackend
) -> StoredFileRef | None:
    if file is None or not file.filename:
        return None
    if not settings.cloudinary_cloud_name:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Storage is not configured"
        )
    content = await file.read()
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds the 25 MB limit",
        )
    return await storage.upload(
        content=content,
        filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
    )
