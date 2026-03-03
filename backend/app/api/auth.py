import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.db import get_db
from app.services.auth_service import register_user, login_user

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    tenant_id: uuid.UUID
    email: EmailStr
    password: str
    role: str = "DOCTOR"


class LoginRequest(BaseModel):
    tenant_id: uuid.UUID
    email: EmailStr
    password: str


@router.post("/register")
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    try:
        result = register_user(db, tenant_id=body.tenant_id, email=body.email,
                               password=body.password, role=body.role)
        return {"success": True, "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login")
def login(body: LoginRequest, db: Session = Depends(get_db)):
    try:
        token = login_user(db, tenant_id=body.tenant_id,
                           email=body.email, password=body.password)
        return {"success": True, "data": {"access_token": token, "token_type": "bearer"}}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))