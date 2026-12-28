from dataclasses import dataclass

TECHNICIANS = ["TECH-01", "TECH-02", "TECH-03"]
SLOTS = ["09:00-11:00", "11:00-13:00", "14:00-16:00", "16:00-18:00"]

@dataclass
class Booking:
    customer_id: str
    technician_id: str
    slot: str
    source: str

def build_schedule(visits, waiting_list, occupied=None):
    """Allocate confirmed visits first; cancellations release capacity for the waiting list."""
    occupied = set(occupied or [])
    schedule, handoffs = [], []
    released = []
    for visit in visits:
        outcome = visit["outcome"]
        if outcome == "cancelled":
            released.append(visit)
            continue
        if outcome in ("no_answer", "wrong_key"):
            handoffs.append({"customer_id": visit["customer_id"], "decision": "follow_up",
                             "reason": "No valid confirmation was received."})
            continue
        if outcome == "reschedule_requested":
            handoffs.append({"customer_id": visit["customer_id"], "decision": "human_handoff",
                             "reason": "Reschedule request requires a fresh availability check."})
            continue
        if outcome == "do_not_call":
            handoffs.append({"customer_id": visit["customer_id"], "decision": "suppress_calls",
                             "reason": "Customer opted out of outbound calls."})
            continue
        if outcome != "confirmed":
            continue
        if visit.get("urgent") or visit.get("needs_human"):
            handoffs.append({"customer_id": visit["customer_id"], "decision": "human_handoff",
                             "reason": visit.get("reason") or "Urgent or unclear case."})
            continue
        requested = visit.get("preferred_slot")
        # If the customer asked for a specific slot, never silently move them to another time.
        candidates = ([(tech, requested) for tech in TECHNICIANS] if requested
                      else [(tech, slot) for tech in TECHNICIANS for slot in SLOTS])
        allocated = None
        for tech, slot in candidates:
            if not tech: continue
            if tech not in TECHNICIANS or slot not in SLOTS: continue
            if (tech, slot) not in occupied:
                occupied.add((tech, slot))
                allocated = (tech, slot)
                break
        if allocated:
            schedule.append({"customer_id": visit["customer_id"], "technician_id": allocated[0],
                             "slot": allocated[1], "source": "confirmed_visit"})
        else:
            handoffs.append({"customer_id": visit["customer_id"], "decision": "human_handoff",
                             "reason": "No technician slot is available."})

    # Only cancelled visits release slots. Replace each released visit with one waiting-list customer.
    free_slots = []
    for visit in released:
        tech = visit.get("technician_id")
        slot = visit.get("slot")
        if tech in TECHNICIANS and slot in SLOTS and (tech, slot) not in occupied:
            free_slots.append((tech, slot, visit["customer_id"]))
    for customer, free in zip(waiting_list, free_slots):
        tech, slot, released_customer = free
        occupied.add((tech, slot))
        schedule.append({"customer_id": customer["customer_id"], "technician_id": tech,
                         "slot": slot, "source": "waiting_list",
                         "replaced_customer_id": released_customer})
    return schedule, handoffs
