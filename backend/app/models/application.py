from sqlalchemy import JSON, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ApplicationEnvironment, ApplicationStatus, enum_values


class Application(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("organization_id", "slug", name="uq_application_slug"),
    )

    organization_id: Mapped[str] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"), index=True
    )
    created_by_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    name: Mapped[str] = mapped_column(String(180), index=True)
    slug: Mapped[str] = mapped_column(String(180), index=True)
    environment: Mapped[ApplicationEnvironment] = mapped_column(
        Enum(ApplicationEnvironment, values_callable=enum_values, native_enum=False),
        default=ApplicationEnvironment.DEVELOPMENT,
        nullable=False,
        index=True,
    )
    client_id: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    client_secret_hash: Mapped[str] = mapped_column(String(128))
    redirect_urls: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    allowed_origins: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[ApplicationStatus] = mapped_column(
        Enum(ApplicationStatus, values_callable=enum_values, native_enum=False),
        default=ApplicationStatus.ACTIVE,
        nullable=False,
        index=True,
    )

    organization = relationship("Organization", back_populates="applications")
    tenant = relationship("Tenant", back_populates="applications")
