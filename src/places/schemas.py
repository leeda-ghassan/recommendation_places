from sqlalchemy import (Table, Column, Text, ForeignKey, DateTime, MetaData, func)
from sqlalchemy.dialects.postgresql import UUID

metadata = MetaData()

places = Table(
    "places",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("name", Text),
    Column("description", Text),
    Column("user_id", UUID(as_uuid=True), ForeignKey("users.id")),
    Column("country", Text),
    Column("place", Text),
    Column("created_at", DateTime, server_default=func.now()),
    Column("updated_at", DateTime, server_default=func.now()),
)
