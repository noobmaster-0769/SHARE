import uuid
import sqlalchemy as sa
from sqlalchemy import (
    Table, Column, String, Text, Integer,
    DateTime, ForeignKey, Enum, CheckConstraint, Index, text
)
from sqlalchemy.dialects.postgresql import UUID
from app.db import metadata


tenant = Table(
    "tenant", metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column("name", String(255), nullable=False, unique=True),
    Column("created_at", DateTime(timezone=True),
           server_default=sa.func.now(), nullable=False),
)

user = Table(
    "user", metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column("tenant_id", UUID(as_uuid=True),
           ForeignKey("tenant.id", ondelete="RESTRICT"), nullable=False),
    Column("email", String(320), nullable=False),
    Column("password_hash", Text, nullable=False),
    Column("role", Enum("DOCTOR", "PATIENT", "ADMIN", name="user_role"), nullable=False),
    Column("status", Enum("ACTIVE", "INACTIVE", name="user_status"),
           nullable=False, server_default="ACTIVE"),
    Column("created_at", DateTime(timezone=True),
           server_default=sa.func.now(), nullable=False),
    sa.UniqueConstraint("tenant_id", "email", name="uq_user_tenant_email"),
)

Index("ix_user_tenant_id", user.c.tenant_id)
Index("ix_user_email", user.c.email)

file = Table(
    "file", metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column("tenant_id", UUID(as_uuid=True),
           ForeignKey("tenant.id", ondelete="RESTRICT"), nullable=False),
    Column("patient_id", UUID(as_uuid=True),
           ForeignKey("user.id", ondelete="RESTRICT"), nullable=False),
    Column("name", String(512), nullable=False),
    Column("created_at", DateTime(timezone=True),
           server_default=sa.func.now(), nullable=False),
    Column("deleted_at", DateTime(timezone=True), nullable=True),
)

file_version = Table(
    "file_version", metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column("tenant_id", UUID(as_uuid=True),
           ForeignKey("tenant.id", ondelete="RESTRICT"), nullable=False),
    Column("file_id", UUID(as_uuid=True),
           ForeignKey("file.id", ondelete="RESTRICT"), nullable=False),
    Column("uploaded_by", UUID(as_uuid=True),
           ForeignKey("user.id", ondelete="RESTRICT"), nullable=False),
    Column("storage_key", Text, nullable=False),
    Column("mime_type", String(255), nullable=False),
    Column("size_bytes", Integer, nullable=False),
    Column("version_number", Integer, nullable=False),
    Column("created_at", DateTime(timezone=True),
           server_default=sa.func.now(), nullable=False),
    Column("deleted_at", DateTime(timezone=True), nullable=True),
    CheckConstraint("size_bytes > 0", name="ck_file_version_size_positive"),
    CheckConstraint("version_number > 0", name="ck_file_version_number_positive"),
)

Index("ix_file_version_active", file_version.c.tenant_id, file_version.c.file_id,
      postgresql_where=text("deleted_at IS NULL"))

permission = Table(
    "permission", metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column("tenant_id", UUID(as_uuid=True),
           ForeignKey("tenant.id", ondelete="RESTRICT"), nullable=False),
    Column("file_version_id", UUID(as_uuid=True),
           ForeignKey("file_version.id", ondelete="RESTRICT"), nullable=False),
    Column("granted_to", UUID(as_uuid=True),
           ForeignKey("user.id", ondelete="RESTRICT"), nullable=False),
    Column("granted_by", UUID(as_uuid=True),
           ForeignKey("user.id", ondelete="RESTRICT"), nullable=False),
    Column("granted_at", DateTime(timezone=True),
           server_default=sa.func.now(), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    Column("revoked_at", DateTime(timezone=True), nullable=True),
)

Index("ix_permission_active", permission.c.tenant_id, permission.c.granted_to,
      permission.c.file_version_id, postgresql_where=text("revoked_at IS NULL"))

audit_log = Table(
    "audit_log", metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
    Column("tenant_id", UUID(as_uuid=True),
           ForeignKey("tenant.id", ondelete="RESTRICT"), nullable=False),
    Column("permission_id", UUID(as_uuid=True), nullable=True),
    Column("doctor_id", UUID(as_uuid=True),
           ForeignKey("user.id", ondelete="RESTRICT"), nullable=False),
    Column("file_version_id", UUID(as_uuid=True), nullable=True),
    Column("outcome", String(64), nullable=False),
    Column("deny_reason", String(255), nullable=True),
    Column("accessed_at", DateTime(timezone=True),
           server_default=sa.func.now(), nullable=False),
)