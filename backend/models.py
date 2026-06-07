from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


ProviderId = Literal["claude", "codex", "gemini"]
ProviderStatus = Literal["normal", "warning", "critical", "offline"]
ConnectionMode = Literal["wifi", "serial"]


class Provider(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: ProviderId
    displayName: str
    usagePercent: int = Field(ge=0, le=100)
    limit: int = Field(ge=0)
    remaining: int = Field(ge=0)
    resetTime: datetime | None = None
    updatedAt: datetime
    status: ProviderStatus

    @model_validator(mode="after")
    def remaining_cannot_exceed_limit(self) -> "Provider":
        if self.remaining > self.limit:
            raise ValueError("remaining must be less than or equal to limit")
        return self


class SystemStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")

    providers: list[Provider]
    serverTime: datetime
    connectionMode: ConnectionMode


class ProviderUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usagePercent: int | None = Field(default=None, ge=0, le=100)
    limit: int | None = Field(default=None, ge=0)
    remaining: int | None = Field(default=None, ge=0)
    resetTime: datetime | None = None

    @model_validator(mode="after")
    def remaining_cannot_exceed_limit_when_both_present(self) -> "ProviderUpdateRequest":
        if self.limit is not None and self.remaining is not None and self.remaining > self.limit:
            raise ValueError("remaining must be less than or equal to limit")
        return self


class StoredProvider(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usagePercent: int = Field(ge=0, le=100)
    limit: int = Field(ge=0)
    remaining: int = Field(ge=0)
    resetTime: datetime | None = None
    updatedAt: datetime

    @model_validator(mode="after")
    def remaining_cannot_exceed_limit(self) -> "StoredProvider":
        if self.remaining > self.limit:
            raise ValueError("remaining must be less than or equal to limit")
        return self


class ProviderStore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    providers: dict[ProviderId, StoredProvider]


class SerialProvider(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: ProviderId
    pct: int = Field(ge=0, le=100)
    rem: int = Field(ge=0)
    st: Literal["N", "W", "C", "X"]
    # Optional extras — only Claude populates these today; ESP32 treats missing
    # fields as "not available" and falls back to placeholder text.
    srst: int | None = Field(default=None, ge=0)            # session reset (unix seconds)
    wpct: int | None = Field(default=None, ge=0, le=100)    # weekly % used
    wrst: int | None = Field(default=None, ge=0)            # weekly reset (unix seconds)
    mdl: str | None = Field(default=None, max_length=32)    # actual model in use (e.g. "claude-opus-4-7")
    cpct: int | None = Field(default=None, ge=0, le=100)    # context window % (input+cacheCreate+cacheRead / ctx_window)


class SerialMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    providers: list[SerialProvider]
    ts: int = Field(ge=0)
