from __future__ import annotations

import enum
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Enum, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class ControlMode(str, enum.Enum):
    """How a room should be controlled by the relay."""

    CMS = "cms"
    CMS_FIRST = "cms_first"
    LEGACY = "legacy"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class RoomMapping(Base):
    """Maps a Windows lectern PC to one Epiphan target."""

    __tablename__ = "room_mappings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    computer_name: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    epiphan_ip: Mapped[str] = mapped_column(String(255), nullable=False)
    epiphan_recorder_id: Mapped[str] = mapped_column(String(64), nullable=False)
    control_mode: Mapped[ControlMode] = mapped_column(
        Enum(ControlMode, native_enum=False, values_callable=lambda values: [item.value for item in values]),
        default=ControlMode.CMS_FIRST,
        nullable=False,
    )
    expected_client_subject: Mapped[str | None] = mapped_column(String(512), nullable=True)
    expected_client_serial: Mapped[str | None] = mapped_column(String(128), nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    def normalise(self) -> None:
        self.computer_name = normalise_computer_name(self.computer_name)


def normalise_computer_name(value: str) -> str:
    return value.strip().upper()
