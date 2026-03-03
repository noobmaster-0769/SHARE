import uuid
from datetime import datetime, timedelta, timezone
import bcrypt
from jose import jwt, JWTError
import sqlalchemy as sa
from sqlalchemy.orm import Session
from app.config import settings
from app.models.tables import user


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(user_id: uuid.UUID, tenant_id: uuid.UUID, role: str) -> str:
    payload = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as e:
        raise ValueError(f"Invalid token: {e}")


def register_user(db: Session, *, tenant_id: uuid.UUID, email: str,
                  password: str, role: str) -> dict:
    existing = db.execute(
        sa.select(user).where(user.c.tenant_id == tenant_id, user.c.email == email)
    ).fetchone()
    if existing:
        raise ValueError("Email already registered in this tenant")
    new_id = uuid.uuid4()
    db.execute(user.insert().values(
        id=new_id, tenant_id=tenant_id, email=email,
        password_hash=hash_password(password), role=role, status="ACTIVE",
    ))
    db.commit()
    return {"user_id": str(new_id), "email": email, "role": role}


def login_user(db: Session, *, tenant_id: uuid.UUID, email: str, password: str) -> str:
    row = db.execute(
        sa.select(user).where(
            user.c.tenant_id == tenant_id,
            user.c.email == email,
            user.c.status == "ACTIVE",
        )
    ).fetchone()
    if not row or not verify_password(password, row.password_hash):
        raise ValueError("Invalid credentials")
    return create_access_token(row.id, row.tenant_id, row.role)