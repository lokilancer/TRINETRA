"""Protected Windows-agent endpoints. Presence is in-memory in this prototype."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Response, status
from ..schemas import AgentHeartbeat, AgentStatus
from ..security import require_agent_token

router = APIRouter(prefix="/v1/agent", tags=["agent"], dependencies=[Depends(require_agent_token)])
_connected_devices: dict[str, AgentStatus] = {}


@router.post("/heartbeat", response_model=AgentStatus)
async def heartbeat(payload: AgentHeartbeat) -> AgentStatus:
    record = AgentStatus(
        device_id=payload.device_id,
        device_name=payload.device_name,
        agent_version=payload.agent_version,
        platform=payload.platform,
        online=payload.online,
        last_seen=datetime.now(timezone.utc),
    )
    _connected_devices[payload.device_id] = record
    return record


@router.get("/commands/next", status_code=status.HTTP_204_NO_CONTENT)
async def next_command() -> Response:
    """The queue is not implemented; this endpoint deliberately returns no work."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)
