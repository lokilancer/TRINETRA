"""Validated API payloads."""
from pydantic import BaseModel, Field

class PairingSessionRequest(BaseModel):
    device_name: str = Field(min_length=1, max_length=100, pattern=r"^[^\x00-\x1f]+$")

class PairingExchangeRequest(BaseModel):
    code: str = Field(min_length=20, max_length=100)
    device_name: str = Field(min_length=1, max_length=100)
    device_key: str = Field(min_length=8, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")

class AgentHeartbeat(BaseModel):
    agent_version: str = Field(default="0.2.0", max_length=30)
    online: bool = True
