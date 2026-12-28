from typing import Literal, Optional
from pydantic import BaseModel, Field

class CustomerDetails(BaseModel):
    appliance_problem: Optional[str] = None
    address_landmark: Optional[str] = None
    preferred_time_slot: Optional[str] = None
    language: Literal["Hindi", "English", "Mixed", "Unknown"] = "Unknown"
    urgency: Literal["normal", "urgent", "unknown"] = "unknown"
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    customer_available: Optional[bool] = None
    needs_human: bool = False
    handoff_reason: Optional[str] = None

class CallResponse(BaseModel):
    customer_id: str
    response_key: Optional[str]
    outcome: Literal["confirmed", "cancelled", "reschedule_requested", "no_answer", "wrong_key", "do_not_call"]
    message: str

class WorkflowResult(BaseModel):
    customer_id: str
    call: CallResponse
    details: Optional[CustomerDetails] = None
    decision: str
    reason: str
    human_handoff: bool = False
