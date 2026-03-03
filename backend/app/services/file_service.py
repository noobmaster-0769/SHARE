import uuid
import boto3
import sqlalchemy as sa
from sqlalchemy.orm import Session
from app.config import settings
from app.models.tables import file, file_version


def _minio_client():
    return boto3.client(
        "s3",
        endpoint_url=f"http://{settings.minio_endpoint}",
        aws_access_key_id=settings.minio_access_key,
        aws_secret_access_key=settings.minio_secret_key,
    )


def _ensure_bucket(client):
    try:
        client.head_bucket(Bucket=settings.minio_bucket)
    except Exception:
        client.create_bucket(Bucket=settings.minio_bucket)


def upload_file(db: Session, *, tenant_id: uuid.UUID, patient_id: uuid.UUID,
                uploaded_by: uuid.UUID, file_name: str, mime_type: str,
                content: bytes) -> dict:
    file_id = uuid.uuid4()
    db.execute(file.insert().values(
        id=file_id, tenant_id=tenant_id,
        patient_id=patient_id, name=file_name,
    ))

    version_count = db.execute(
        sa.select(sa.func.count()).where(file_version.c.file_id == file_id)
    ).scalar()
    version_number = (version_count or 0) + 1

    fv_id = uuid.uuid4()
    storage_key = f"{tenant_id}/{patient_id}/{file_id}/{fv_id}"

    client = _minio_client()
    _ensure_bucket(client)
    client.put_object(
        Bucket=settings.minio_bucket,
        Key=storage_key,
        Body=content,
        ContentType=mime_type,
        ContentLength=len(content),
    )

    db.execute(file_version.insert().values(
        id=fv_id, tenant_id=tenant_id, file_id=file_id,
        uploaded_by=uploaded_by, storage_key=storage_key,
        mime_type=mime_type, size_bytes=len(content),
        version_number=version_number,
    ))
    db.commit()
    return {"file_id": str(file_id), "file_version_id": str(fv_id)}