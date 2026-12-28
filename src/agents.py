import os
import re
from .models import CallResponse, CustomerDetails
from .knowledge import answer_from_knowledge

IVR_PROMPT = "Press 1 to confirm tomorrow’s visit, 2 to cancel, 3 to reschedule."

def calling_agent(customer_id: str, key: str | None) -> CallResponse:
    if key is None:
        return CallResponse(customer_id=customer_id, response_key=None, outcome="no_answer",
                            message="We could not reach you. Your service team will follow up.")
    key = str(key).strip().upper()
    outcomes = {
        "1": ("confirmed", "Thank you. Your visit is confirmed. I will collect a few details."),
        "2": ("cancelled", "Your cancellation request has been recorded. Thank you."),
        "3": ("reschedule_requested", "Your reschedule request is recorded. Please tell us a suitable time.")
    }
    if key == "DNC":
        return CallResponse(customer_id=customer_id, response_key=key, outcome="do_not_call",
                            message="Your request not to receive further calls has been recorded.")
    if key in outcomes:
        outcome, message = outcomes[key]
        return CallResponse(customer_id=customer_id, response_key=key, outcome=outcome, message=message)
    return CallResponse(customer_id=customer_id, response_key=key, outcome="wrong_key",
                        message="Sorry, that is not a valid choice. Please press 1 to confirm, 2 to cancel, or 3 to reschedule.")

def _language(text: str) -> str:
    has_hi = bool(re.search(r"[\u0900-\u097F]", text))
    has_en = bool(re.search(r"[A-Za-z]", text))
    if has_hi and has_en: return "Mixed"
    if has_hi: return "Hindi"
    if has_en: return "English"
    return "Unknown"

def extract_details_rules(text: str) -> CustomerDetails:
    raw, q = text.strip(), text.strip().lower()
    urgent_terms = ["burning smell", "smoke", "sparking", "जलने की गंध", "धुआं", "चिंगारी"]
    urgent = any(term in q for term in urgent_terms)
    contradiction = any(term in q for term in [
        "will not be home", "won't be home", "not be home", "not available", "cannot be home",
        "घर पर नहीं", "मैं घर पर नहीं", "नहीं आ पाऊंगा", "नहीं रहूंगा"
    ])
    vague = any(term in q for term in ["after lunch", "sometime", "maybe", "कभी भी", "दोपहर के बाद", "शायद"])
    time_match = re.search(r"\b(9|10|11|12|1|2|3|4|5|6)\s*(am|pm)\b", q)
    slot = time_match.group(0).upper().replace(" ", "") if time_match and not vague else None

    landmark = None
    lm = re.search(r"(?:near|opposite|behind|next to|landmark(?: is)?|के सामने|के पीछे)\s+([^,.]+)", raw, re.I)
    if lm: landmark = lm.group(1).strip()

    problem = None
    problem_markers = ["washing machine", "refrigerator", "fridge", "microwave", "ac ", "air conditioner",
                       "leaking", "not cooling", "not working", "noise", "खराब", "लीक", "ठंडा नहीं"]
    if urgent or any(term in q for term in problem_markers):
        problem = raw

    available = False if contradiction else True if raw else None
    reason = None
    if urgent:
        reason = "Urgent safety signal reported; route to a human immediately."
    elif contradiction:
        reason = "Customer's spoken statement contradicts the keypad confirmation."
    elif vague:
        reason = "Preferred time is vague; an exact slot must be confirmed."
    elif not raw:
        reason = "No repair details were supplied."

    needs_human = bool(urgent or contradiction or vague or not raw)
    confidence = 0.96 if urgent or contradiction else 0.82 if problem or slot or landmark else 0.35
    return CustomerDetails(
        appliance_problem=problem, address_landmark=landmark, preferred_time_slot=slot,
        language=_language(raw), urgency="urgent" if urgent else "normal" if raw else "unknown",
        confidence=confidence, customer_available=available, needs_human=needs_human,
        handoff_reason=reason
    )

def detail_agent(text: str) -> CustomerDetails:
    """Use LangChain structured output when configured; keep a deterministic offline fallback."""
    if os.getenv("OPENAI_API_KEY"):
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_openai import ChatOpenAI
            prompt = ChatPromptTemplate.from_messages([
                ("system", "Extract the customer's appliance problem, landmark, preferred time, language, urgency and availability. Never invent missing fields. Treat burning smell, smoke or sparking as urgent. Treat 'I will not be home' and equivalents as a contradiction/availability false. Vague times need human handoff. Return the exact requested schema."),
                ("human", "{customer_text}")
            ])
            chain = prompt | ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0).with_structured_output(CustomerDetails)
            result = chain.invoke({"customer_text": text})
            # Safety checks must not depend solely on model interpretation.
            rules = extract_details_rules(text)
            if rules.urgency == "urgent" or rules.customer_available is False or rules.needs_human:
                return rules
            return result
        except Exception:
            return extract_details_rules(text)
    return extract_details_rules(text)

def decision_agent(call: CallResponse, details: CustomerDetails | None):
    if call.outcome == "cancelled":
        return "release_slot", "Customer cancelled the visit; the freed slot can be offered to the waiting list.", False
    if call.outcome == "no_answer":
        return "follow_up", "No answer; do not treat the visit as confirmed.", True
    if call.outcome == "wrong_key":
        return "retry_or_follow_up", "Invalid keypad response; retry once, then send to staff.", True
    if call.outcome == "do_not_call":
        return "suppress_calls", "Customer opted out; suppress future outbound calls.", False
    if call.outcome == "reschedule_requested":
        if details and details.needs_human:
            return "human_handoff", details.handoff_reason or "Reschedule details are unclear.", True
        return "reschedule_review", "Customer requested a new time; check technician availability before changing the booking.", True
    if details is None:
        return "human_handoff", "Required repair details were not collected.", True
    if details.urgency == "urgent":
        return "urgent_human_handoff", details.handoff_reason or "Urgent safety issue.", True
    if details.customer_available is False:
        return "human_handoff", details.handoff_reason or "Customer says they will not be home.", True
    if details.needs_human:
        return "human_handoff", details.handoff_reason or "Details are incomplete or ambiguous.", True
    return "ready_for_scheduling", "Customer confirmed and supplied sufficiently clear details.", False

def customer_question_agent(question: str) -> dict:
    return answer_from_knowledge(question)
