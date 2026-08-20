"""
Execution Trace and Audit Log System for AgentGuard.
Logs, tracks, and manages every tool execution and security guard event.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from enum import Enum


class TraceStatus(str, Enum):
    EXECUTED = "EXECUTED"
    BLOCKED = "BLOCKED"
    PENDING = "PENDING"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class TraceEvent(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    id: int
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    result: Optional[Dict[str, Any]] = None
    status: TraceStatus
    timestamp: str
    duration_ms: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class TraceManager:
    """Manages the chronological audit trace events for the agent."""
    
    def __init__(self):
        self._events: List[TraceEvent] = []
        self._counter: int = 0

    def add_event(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        result: Optional[Dict[str, Any]],
        status: TraceStatus | str,
        duration_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> TraceEvent:
        """Record a new tool execution or security event into the audit trace."""
        self._counter += 1
        
        # Formatted timestamp matching requirement e.g. "1:13:36 PM" or "%I:%M:%S %p"
        now = datetime.now()
        timestamp = now.strftime("%I:%M:%S %p").lstrip("0")
        
        event = TraceEvent(
            id=self._counter,
            tool_name=tool_name,
            arguments=arguments or {},
            result=result,
            status=TraceStatus(status) if isinstance(status, str) else status,
            timestamp=timestamp,
            duration_ms=duration_ms,
            metadata=metadata
        )
        self._events.append(event)
        return event

    def get_events(self) -> List[Dict[str, Any]]:
        """Return all events as list of dictionaries."""
        return [event.model_dump() for event in self._events]

    def get_raw_events(self) -> List[TraceEvent]:
        """Return raw TraceEvent objects."""
        return list(self._events)

    def count(self) -> int:
        """Return total number of logged events."""
        return len(self._events)

    def update_event_status(self, tool_name: str, old_status: TraceStatus, new_status: TraceStatus, result: Optional[Dict[str, Any]] = None):
        """Update the status of a specific event (e.g. PENDING -> EXECUTED or REJECTED)."""
        for event in reversed(self._events):
            if event.tool_name == tool_name and event.status == old_status:
                event.status = new_status
                if result is not None:
                    event.result = result
                break

    def clear(self):
        """Reset the trace audit log."""
        self._events.clear()
        self._counter = 0
