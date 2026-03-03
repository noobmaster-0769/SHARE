import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth_service import decode_token

bearer = HTTPBearer()


class CurrentUser:
    def __init__(self, user_id: uuid.UUID, tenant_id: uuid.UUID, role: str):
        self.user_id = user_id
        self.tenant_id = tenant_id
        self.role = role


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
) -> CurrentUser:
    try:
        payload = decode_token(credentials.credentials)
        return CurrentUser(
            user_id=uuid.UUID(payload["sub"]),
            tenant_id=uuid.UUID(payload["tenant_id"]),
            role=payload["role"],
        )
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid or expired token")


def require_doctor(current: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if current.role not in ("DOCTOR", "ADMIN"):
        raise HTTPException(status_code=403, detail="Doctor role required")
    return current