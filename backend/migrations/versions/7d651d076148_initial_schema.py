"""initial_schema

Revision ID: 7d651d076148
Revises: 
Create Date: 2026-03-03 14:53:49.902693

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '7d651d076148'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('tenant',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('name')
    )
    op.create_table('user',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('tenant_id', sa.UUID(), nullable=False),
    sa.Column('email', sa.String(length=320), nullable=False),
    sa.Column('password_hash', sa.Text(), nullable=False),
    sa.Column('role', sa.Enum('DOCTOR', 'PATIENT', 'ADMIN', name='user_role'), nullable=False),
    sa.Column('status', sa.Enum('ACTIVE', 'INACTIVE', name='user_status'), server_default='ACTIVE', nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('tenant_id', 'email', name='uq_user_tenant_email')
    )
    op.create_index('ix_user_email', 'user', ['email'], unique=False)
    op.create_index('ix_user_tenant_id', 'user', ['tenant_id'], unique=False)
    op.create_table('audit_log',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('tenant_id', sa.UUID(), nullable=False),
    sa.Column('permission_id', sa.UUID(), nullable=True),
    sa.Column('doctor_id', sa.UUID(), nullable=False),
    sa.Column('file_version_id', sa.UUID(), nullable=True),
    sa.Column('outcome', sa.String(length=64), nullable=False),
    sa.Column('deny_reason', sa.String(length=255), nullable=True),
    sa.Column('accessed_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['doctor_id'], ['user.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('file',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('tenant_id', sa.UUID(), nullable=False),
    sa.Column('patient_id', sa.UUID(), nullable=False),
    sa.Column('name', sa.String(length=512), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['patient_id'], ['user.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('file_version',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('tenant_id', sa.UUID(), nullable=False),
    sa.Column('file_id', sa.UUID(), nullable=False),
    sa.Column('uploaded_by', sa.UUID(), nullable=False),
    sa.Column('storage_key', sa.Text(), nullable=False),
    sa.Column('mime_type', sa.String(length=255), nullable=False),
    sa.Column('size_bytes', sa.Integer(), nullable=False),
    sa.Column('version_number', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
    sa.CheckConstraint('size_bytes > 0', name='ck_file_version_size_positive'),
    sa.CheckConstraint('version_number > 0', name='ck_file_version_number_positive'),
    sa.ForeignKeyConstraint(['file_id'], ['file.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['uploaded_by'], ['user.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_file_version_active', 'file_version', ['tenant_id', 'file_id'], unique=False, postgresql_where=sa.text('deleted_at IS NULL'))
    op.create_table('permission',
    sa.Column('id', sa.UUID(), nullable=False),
    sa.Column('tenant_id', sa.UUID(), nullable=False),
    sa.Column('file_version_id', sa.UUID(), nullable=False),
    sa.Column('granted_to', sa.UUID(), nullable=False),
    sa.Column('granted_by', sa.UUID(), nullable=False),
    sa.Column('granted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
    sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['file_version_id'], ['file_version.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['granted_by'], ['user.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['granted_to'], ['user.id'], ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['tenant_id'], ['tenant.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_permission_active', 'permission', ['tenant_id', 'granted_to', 'file_version_id'], unique=False, postgresql_where=sa.text('revoked_at IS NULL'))

    op.execute("""
        CREATE OR REPLACE FUNCTION prevent_file_version_update()
        RETURNS TRIGGER AS $$
        BEGIN
            RAISE EXCEPTION 'file_version rows are immutable.';
        END;
        $$ LANGUAGE plpgsql;
    """)
    op.execute("""
        CREATE TRIGGER trg_file_version_immutable
        BEFORE UPDATE ON file_version
        FOR EACH ROW EXECUTE FUNCTION prevent_file_version_update();
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_file_version_immutable ON file_version;")
    op.execute("DROP FUNCTION IF EXISTS prevent_file_version_update;")
    op.drop_index('ix_permission_active', table_name='permission', postgresql_where=sa.text('revoked_at IS NULL'))
    op.drop_table('permission')
    op.drop_index('ix_file_version_active', table_name='file_version', postgresql_where=sa.text('deleted_at IS NULL'))
    op.drop_table('file_version')
    op.drop_table('file')
    op.drop_table('audit_log')
    op.drop_index('ix_user_tenant_id', table_name='user')
    op.drop_index('ix_user_email', table_name='user')
    op.drop_table('user')
    op.drop_table('tenant')