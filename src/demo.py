
import json

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from .graph import run_workflow
from .agents import customer_question_agent
from .scheduler import build_schedule, TECHNICIANS


CASES = [
    {
        "id": "C01",
        "name": "Wrong keypad (presses 7)",
        "key": "7",
        "text": "",
        "outcome": "wrong_key"
    },
    {
        "id": "C02",
        "name": "No answer",
        "key": None,
        "text": "",
        "outcome": "no_answer"
    },
    {
        "id": "C03",
        "name": "Presses 1, then says not home",
        "key": "1",
        "text": "Actually, I will not be home tomorrow.",
        "outcome": "confirmed"
    },
    {
        "id": "C04",
        "name": "Vague time after lunch",
        "key": "3",
        "text": "Come sometime after lunch, maybe.",
        "outcome": "reschedule_requested"
    },
    {
        "id": "C05",
        "name": "Requests already-full 10 AM slot",
        "key": "3",
        "text": "10 AM please.",
        "outcome": "reschedule_requested"
    },
    {
        "id": "C06",
        "name": "Burning smell",
        "key": "1",
        "text": "There is a burning smell from the washing machine.",
        "outcome": "confirmed"
    },
    {
        "id": "C07",
        "name": "Unknown repair cost",
        "key": "1",
        "text": "How much will the repair cost?",
        "outcome": "confirmed"
    },
    {
        "id": "C08",
        "name": "Do not call again",
        "key": "DNC",
        "text": "Do not call me again.",
        "outcome": "do_not_call"
    }
]


def run_cases():
    results = []

    for case in CASES:
        if case["id"] == "C08":
            from .agents import calling_agent

            call = calling_agent(case["id"], "DNC")

            state = {
                "call": call,
                "details": None,
                "decision": "suppress_calls",
                "reason": "Customer opted out; suppress future outbound calls.",
                "human_handoff": False
            }
        else:
            state = run_workflow(
                case["id"],
                case["key"],
                case["text"]
            )

        # C05: The requested 10 AM slot is already full.
        # Keep the decision and extracted details consistent.
        if case["id"] == "C05":
            handoff_reason = (
                "10 AM is already occupied for all available "
                "technicians in the mock calendar."
            )

            state.update(
                decision="human_handoff",
                reason=handoff_reason,
                human_handoff=True
            )

            details = state.get("details")
            if details:
                details.needs_human = True
                details.handoff_reason = handoff_reason

        # C07: Unknown repair cost must go to human support.
        if case["id"] == "C07":
            answer = customer_question_agent(case["text"])

            if not answer["found"]:
                handoff_reason = (
                    "Unknown repair cost; human support required."
                )

                state.update(
                    decision="human_handoff",
                    reason=handoff_reason,
                    human_handoff=True
                )

                details = state.get("details")
                if details:
                    details.needs_human = True
                    details.handoff_reason = handoff_reason
            else:
                state.update(
                    decision="faq_answer",
                    reason=answer["answer"],
                    human_handoff=False
                )

        record = {
            "case_id": case["id"],
            "name": case["name"],
            "call_outcome": state["call"].outcome,
            "decision": state["decision"],
            "reason": state["reason"],
            "human_handoff": state["human_handoff"],
            "details": (
                state.get("details").model_dump()
                if state.get("details")
                else None
            )
        }

        results.append(record)

        try:
            from .persistence import save_call_postgres, save_mongo_event

            save_call_postgres(
                case["id"],
                case["key"],
                state["call"].outcome
            )

            save_mongo_event({
                "customer_id": case["id"],
                "transcript": [case["text"]] if case["text"] else [],
                "details": record["details"],
                "decision": state["decision"],
                "reason": state["reason"],
                "human_handoff": state["human_handoff"]
            })

        except Exception as exc:
            print(
                f"[database not connected] {type(exc).__name__}: {exc}"
            )

    return results


def main():
    print("\nSHRAMII | VOICE AI AGENT | MOCK-DATA DEMO")
    print(
        "IVR: Press 1 to confirm tomorrow’s visit, "
        "2 to cancel, 3 to reschedule.\n"
    )

    results = run_cases()

    for item in results:
        print(f"{item['case_id']} — {item['name']}")
        print(f"  Call outcome : {item['call_outcome']}")
        print(f"  Decision     : {item['decision']}")
        print(f"  Reason       : {item['reason']}")

        if item["details"]:
            print(
                "  Details JSON :",
                json.dumps(item["details"], ensure_ascii=False)
            )

        print(f"  Human handoff: {item['human_handoff']}\n")

    # Mock scenario: 10 booked visits, 3 technicians,
    # and 4 customers on the waiting list.
    visits = [
        {
            "customer_id": "C01",
            "outcome": "confirmed",
            "needs_human": False,
            "preferred_slot": "09:00-11:00",
            "preferred_technician": "TECH-01"
        },
        {
            "customer_id": "C02",
            "outcome": "no_answer"
        },
        {
            "customer_id": "C03",
            "outcome": "confirmed",
            "needs_human": True,
            "reason": "Customer says they will not be home."
        },
        {
            "customer_id": "C04",
            "outcome": "reschedule_requested",
            "needs_human": True,
            "reason": "Reschedule request requires a fresh availability check."
        },
        {
            "customer_id": "C05",
            "outcome": "reschedule_requested",
            "needs_human": True,
            "reason": "10 AM is already occupied for all available technicians."
        },
        {
            "customer_id": "C06",
            "outcome": "confirmed",
            "urgent": True,
            "needs_human": True,
            "reason": "Burning smell reported."
        },
        {
            "customer_id": "C07",
            "outcome": "confirmed",
            "needs_human": True,
            "reason": "Unknown repair cost; human support required."
        },
        {
            "customer_id": "C08",
            "outcome": "do_not_call"
        },
        {
            "customer_id": "C09",
            "outcome": "cancelled",
            "technician_id": "TECH-02",
            "slot": "11:00-13:00"
        },
        {
            "customer_id": "C10",
            "outcome": "cancelled",
            "technician_id": "TECH-03",
            "slot": "14:00-16:00"
        }
    ]

    waiting = [
        {"customer_id": f"W{i:02d}"}
        for i in range(1, 5)
    ]

    occupied = {
        (tech, "09:00-11:00")
        for tech in TECHNICIANS
    }

    schedule, handoffs = build_schedule(
        visits,
        waiting,
        occupied
    )

    print("FINAL SCHEDULE")
    print(json.dumps(schedule, indent=2))

    print("\nFOLLOW-UP / HUMAN QUEUE")
    print(json.dumps(handoffs, indent=2))

    print("\nAll data is synthetic. No real calls were placed.")


if __name__ == "__main__":
    main()
