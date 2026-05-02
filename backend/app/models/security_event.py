from sqlalchemy import JSON, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import SecurityEventType, SecuritySeverity, enum_values


class SecurityEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "security_events"

    organization_id: Mapped[str | None] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    event_type: Mapped[SecurityEventType] = mapped_column(
        Enum(SecurityEventType, values_callable=enum_values, native_enum=False),
        nullable=False,
        index=True,
    )
    severity: Mapped[SecuritySeverity] = mapped_column(
        Enum(SecuritySeverity, values_callable=enum_values, native_enum=False),
        default=SecuritySeverity.INFO,
        nullable=False,
        index=True,
    )
    ip_address: Mapped[str | None] = mapped_column(String(80))
    user_agent: Mapped[str | None] = mapped_column(String(500))
    metadata_json: Mapped[dict] = mapped_column(
        "metadata", JSON, default=dict, nullable=False
    )
