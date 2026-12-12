"""Esquema inicial de AgriMarket."""
from alembic import op
from sqlalchemy import table, column, String, Integer
from agrimarket.database import Base
from agrimarket import models  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    Base.metadata.create_all(bind=op.get_bind())
    counters = table("sequence_counters", column("key", String), column("value", Integer))
    op.bulk_insert(counters, [{"key": "purchase_request", "value": 1000}])


def downgrade():
    Base.metadata.drop_all(bind=op.get_bind())
