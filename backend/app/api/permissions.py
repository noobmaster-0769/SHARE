import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db import get_db
from app.dependencies import require_doctor, CurrentUser
from app.services.permission_service import grant_permission, revoke_permission

router = APIRouter(prefix="/permissions", tags=["permissions"])


class GrantRequest(BaseModel):
    file_version_id: uuid.UUID
    granted_to: uuid.UUID
    expires_at: datetime


@router.post("")
def grant(body: GrantRequest, db: Session = Depends(get_db),
          current: CurrentUser = Depends(require_doctor)):
    try:
        result = grant_permission(
            db, tenant_id=current.tenant_id, file_version_id=body.file_version_id,
            granted_by=current.user_id, granted_to=body.granted_to,
            expires_at=body.expires_at,
        )
        return {"success": True, "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{permission_id}/revoke")
def revoke(permission_id: uuid.UUID, db: Session = Depends(get_db),
           current: CurrentUser = Depends(require_doctor)):
    try:
        revoke_permission(db, permission_id=permission_id,
                          tenant_id=current.tenant_id, revoked_by=current.user_id)
        return {"success": True, "data": {"revoked": True}}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))