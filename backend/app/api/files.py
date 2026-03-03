import uuid
import sqlalchemy as sa
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import get_current_user, require_doctor, CurrentUser
from app.services.file_service import upload_file, _minio_client
from app.services.authorize import authorize, AuthorizeOutcome
from app.models.tables import file_version as fv_table
from app.config import settings

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload")
async def upload(
    patient_id: uuid.UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(require_doctor),
):
    content = await file.read()
    try:
        result = upload_file(
            db, tenant_id=current.tenant_id, patient_id=patient_id,
            uploaded_by=current.user_id, file_name=file.filename,
            mime_type=file.content_type or "application/octet-stream",
            content=content,
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{file_version_id}/access")
def access_file(
    file_version_id: uuid.UUID,
    permission_id: uuid.UUID,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
):
    result = authorize(
        db=db, permission_id=permission_id,
        doctor_id=current.user_id, tenant_id=current.tenant_id,
    )

    if result.outcome == AuthorizeOutcome.OK:
        row = db.execute(
            sa.select(fv_table.c.storage_key)
            .where(fv_table.c.id == result.file_version_id)
        ).fetchone()
        client = _minio_client()
        url = client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.minio_bucket, "Key": row.storage_key},
            ExpiresIn=60,
        )
        return {"success": True, "data": {"url": url}}

    if result.outcome in (
        AuthorizeOutcome.DENY_PERMISSION_NOT_FOUND,
        AuthorizeOutcome.DENY_TENANT_MISMATCH,
        AuthorizeOutcome.DENY_WRONG_DOCTOR,
    ):
        raise HTTPException(status_code=404, detail="Not found")

    raise HTTPException(status_code=403, detail="Access denied")