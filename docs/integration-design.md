# Booking platform integration design

**Flow:** Booking platform → confirmation-session API → agent orchestration → telephony provider → signed webhooks → agent state → booking update / technician scheduler / human queue.

**APIs**
- `POST /v1/visits/{visit_id}/confirmation-session`: customer ID, visit date, locale, consent and correlation ID.
- `PATCH /v1/visits/{visit_id}`: confirmed, cancelled or reschedule-requested status.
- `POST /v1/assignments`: commit technician and exact slot after availability validation.
- `POST /v1/handoffs`: create staff task with urgency, transcript, extracted fields and decision reason.

**Webhooks**
- `POST /webhooks/telephony/status`: ringing, answered, completed, busy and no-answer events.
- `POST /webhooks/telephony/input`: keypad digits and speech-to-text result.
- `POST /webhooks/booking/changed`: booking cancellation and technician availability updates.

**Storage**
- PostgreSQL: customers, visits, technicians, waiting_list, call_responses and final_schedule. Foreign keys and transactions preserve consistency; a GiST exclusion constraint blocks overlapping assignments for one technician.
- MongoDB: call_transcripts, extracted_details and agent_decision_logs. Documents contain visit/customer/call IDs, timestamp, locale, transcript, structured extraction, decision, reason and handoff flag.

**Failure handling**
- No answer/busy: persist attempt, retry only within configured contact window/attempt limit, then staff follow-up.
- Invalid keypad: explain valid options, allow one retry, then staff follow-up.
- Low ASR confidence, missing landmark or vague time: do not guess; human review.
- Contradiction after keypad confirmation: later explicit spoken intent overrides the keypad choice.
- Burning smell/smoke/sparking: urgent handoff; no troubleshooting instructions.
- Unknown FAQ/pricing: state that verified information is unavailable and hand off.
- Provider timeout: exponential backoff with idempotency key; prevent duplicate calls.
- Database outage: durable retry queue; never tell customer that a booking is committed before transaction success.
- Scheduling race: transaction plus exclusion constraint rejects overlap; refresh availability and offer alternatives.
- Opt-out: persist do-not-call preference and suppress future outbound calls.

**Security:** Verify webhook signatures/timestamps, use idempotency keys, encrypt contact data, restrict transcript access, define retention/deletion periods and audit staff access. The assessment demo uses mock data only.
