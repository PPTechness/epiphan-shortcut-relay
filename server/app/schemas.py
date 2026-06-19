from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class TriggerAction(str, Enum):
    F9 = "f9"
    F10 = "f10"


class TriggerResponse(BaseModel):
    ok: bool
    message: str
    correlation_id: str = Field(min_length=1)
    effective_action: str | None = None
    error: str | None = None
