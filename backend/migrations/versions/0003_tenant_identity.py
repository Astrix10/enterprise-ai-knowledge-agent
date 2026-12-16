"""Add tenant and user identity, then scope existing documents to a legacy workspace."""

import sqlalchemy as sa
from alembic import op

revision = "0003_tenant_identity"
down_revision = "0002_semantic_vectors"
branch_labels = None
depends_on = None

LEGACY_TENANT_ID = "00000000-0000-4000-8000-000000000001"


def upgrade() -> None:
    """Create identity tables and assign pre-existing documents to a locked legacy tenant."""
    op.create_table(
        "tenants",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("full_name", sa.String(160), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(30), nullable=False, server_default="member"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.execute(
        "INSERT INTO tenants (id, name) VALUES "
        f"('{LEGACY_TENANT_ID}', 'Legacy imported workspace')"
    )
    op.add_column("documents", sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=True))
    op.add_column("documents", sa.Column("owner_id", sa.Uuid(as_uuid=True), nullable=True))
    op.execute(f"UPDATE documents SET tenant_id = '{LEGACY_TENANT_ID}'")
    op.alter_column("documents", "tenant_id", nullable=False)
    op.create_foreign_key(
        "fk_documents_tenant_id",
        "documents",
        "tenants",
        ["tenant_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_documents_owner_id",
        "documents",
        "users",
        ["owner_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index("ix_documents_tenant_id", "documents", ["tenant_id"])


def downgrade() -> None:
    """Remove tenant identity and tenant-scoping columns."""
    op.drop_index("ix_documents_tenant_id", table_name="documents")
    op.drop_constraint("fk_documents_owner_id", "documents", type_="foreignkey")
    op.drop_constraint("fk_documents_tenant_id", "documents", type_="foreignkey")
    op.drop_column("documents", "owner_id")
    op.drop_column("documents", "tenant_id")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    op.drop_table("tenants")
