"""
THE SINGLE ENFORCEMENT POINT.
No other file in the codebase evaluates permission state.
"""
import uuid
from enum import Enum
from dataclasses import dataclass
from typing import Optional
import sqlalchemy as sa
from sqlalchemy.orm import Session
from app.models.tables import permission, user, file_version, audit_log


class AuthorizeOutcome(str, Enum):
    OK = "OK"
    DENY_PERMISSION_NOT_FOUND = "DENY_PERMISSION_NOT_FOUND"
    DENY_REVOKED = "DENY_REVOKED"
    DENY_EXPIRED = "DENY_EXPIRED"
    DENY_DOCTOR_INACTIVE = "DENY_DOCTOR_INACTIVE"
    DENY_TENANT_MISMATCH = "DENY_TENANT_MISMATCH"
    DENY_FILE_DELETED = "DENY_FILE_DELETED"
    DENY_WRONG_DOCTOR = "DENY_WRONG_DOCTOR"


@dataclass
class AuthorizeResult:
    outcome: AuthorizeOutcome
    file_version_id: Optional[uuid.UUID] = None


def authorize(*, db: Session, permission_id: uuid.UUID,
              doctor_id: uuid.UUID, tenant_id: uuid.UUID) -> AuthorizeResult:

    stmt = (
        sa.select(
            permission.c.id.label("permission_id"),
            permission.c.file_version_id,
            permission.c.tenant_id.label("perm_tenant_id"),
            permission.c.granted_to,
            permission.c.revoked_at,
            permission.c.expires_at,
            user.c.status.label("doctor_status"),
            user.c.tenant_id.label("doctor_tenant_id"),
            file_version.c.deleted_at.label("fv_deleted_at"),
            file_version.c.tenant_id.label("fv_tenant_id"),
        )
        .select_from(
            permission
            .join(user, user.c.id == permission.c.granted_to)
            .join(file_version, file_version.c.id == permission.c.file_version_id)
        )
        .where(permission.c.id == permission_id)
    )

    row = db.execute(stmt).fetchone()
    now = datetime.now(timezone.utc)

    if row is None:
        outcome, fv_id = AuthorizeOutcome.DENY_PERMISSION_NOT_FOUND, None
    elif row.granted_to != doctor_id:
        outcome, fv_id = AuthorizeOutcome.DENY_WRONG_DOCTOR, None
    elif row.perm_tenant_id != tenant_id or row.doctor_tenant_id != tenant_id or row.fv_tenant_id != tenant_id:
        outcome, fv_id = AuthorizeOutcome.DENY_TENANT_MISMATCH, None
    elif row.revoked_at is not None:
        outcome, fv_id = AuthorizeOutcome.DENY_REVOKED, None
    elif row.expires_at.replace(tzinfo=timezone.utc) <= now:
        outcome, fv_id = AuthorizeOutcome.DENY_EXPIRED, None
    elif row.doctor_status != "ACTIVE":
        outcome, fv_id = AuthorizeOutcome.DENY_DOCTOR_INACTIVE, None
    elif row.fv_deleted_at is not None:
        outcome, fv_id = AuthorizeOutcome.DENY_FILE_DELETED, None
    else:
        outcome, fv_id = AuthorizeOutcome.OK, row.file_version_id

    db.execute(audit_log.insert().values(
        tenant_id=tenant_id,
        permission_id=permission_id,
        doctor_id=doctor_id,
        file_version_id=fv_id,
        outcome=outcome.value,
        deny_reason=None if outcome == AuthorizeOutcome.OK else outcome.value,
    ))
    db.commit()

    return AuthorizeResult(outcome=outcome, file_version_id=fv_id)


from datetime import datetime, timezone  # noqa — keep at bottom to avoid circular