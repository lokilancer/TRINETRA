"""Validated API payloads and the restricted command vocabulary."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

AllowedAction = Literal[
    "system.status", "system.screenshot", "files.list", "files.upload",
    "files.download", "process.list", "recording.start", "recording.stop",
    "power.schedule_shutdown", "power.schedule_hibernate", "power.cancel",
]


class AgentHeartbeat(BaseModel):
    device_id: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    device_name: str = Field(min_length=1, max_length=100)
    agent_version: str = Field(default="0.1.0", max_length=30)
    platform: Literal["windows"] = "windows"
    online: bool = True


class CommandRequest(BaseModel):
    device_id: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    action: AllowedAction
    parameters: dict = Field(default_factory=dict, max_length=20)


class AgentStatus(BaseModel):
    device_id: str
    device_name: str
    agent_version: str
    platform: str
    online: bool
    last_seen: datetime
