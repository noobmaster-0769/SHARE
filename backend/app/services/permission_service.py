import uuid
from datetime import datetime, timezone
import sqlalchemy as sa
from sqlalchemy.orm import Session
from app.models.tables import permission, user, file_version


def grant_permission(db: Session, *, tenant_id: uuid.UUID,
                     file_version_id: uuid.UUID, granted_by: uuid.UUID,
                     granted_to: uuid.UUID, expires_at: datetime) -> dict:
    fv = db.execute(
        sa.select(file_version).where(
            file_version.c.id == file_version_id,
            file_version.c.tenant_id == tenant_id,
            file_version.c.deleted_at.is_(None),
        )
    ).fetchone()
    if not fv:
        raise ValueError("File version not found or not in tenant")

    grantee = db.execute(
        sa.select(user).where(
            user.c.id == granted_to,
            user.c.tenant_id == tenant_id,
            user.c.role == "DOCTOR",
            user.c.status == "ACTIVE",
        )
    ).fetchone()
    if not grantee:
        raise ValueError("Grantee is not an active doctor in this tenant")

    if expires_at <= datetime.now(timezone.utc):
        raise ValueError("expires_at must be in the future")

    perm_id = uuid.uuid4()
    db.execute(permission.insert().values(
        id=perm_id, tenant_id=tenant_id, file_version_id=file_version_id,
        granted_by=granted_by, granted_to=granted_to,
        expires_at=expires_at, revoked_at=None,
    ))
    db.commit()
    return {"permission_id": str(perm_id)}


def revoke_permission(db: Session, *, permission_id: uuid.UUID,
                      tenant_id: uuid.UUID, revoked_by: uuid.UUID) -> None:
    result = db.execute(
        permission.update()
        .where(
            permission.c.id == permission_id,
            permission.c.tenant_id == tenant_id,
            permission.c.revoked_at.is_(None),
        )
        .values(revoked_at=sa.func.now())
    )
    db.commit()
    if result.rowcount == 0:
        raise ValueError("Permission not found or already revoked")