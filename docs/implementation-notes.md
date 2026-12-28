# Implementation notes

## Decisions made during implementation

- The assignment explicitly allows text simulation, so the demo uses keypad inputs and typed customer replies rather than placing phone calls.
- I kept a deterministic extraction fallback so the eight cases can be reproduced without API access. When an OpenAI key is configured, LangChain structured output is used for normal extraction.
- Safety and contradiction rules are checked deterministically even when the LLM is enabled. This avoids relying on a probabilistic model for urgent escalation.
- The customer’s spoken statement after pressing 1 is treated as the more recent intent. The system does not leave the booking confirmed if the customer says they will not be home.
- A requested time is not silently changed if it is full. The system routes the case for availability review.
- PostgreSQL protects technician allocations with a database-level exclusion constraint, not only an application-level check.
- MongoDB keeps transcripts, extracted fields and decisions as separate document collections because these records can evolve independently.
- The RAG demo only answers from the small authored knowledge base. Unknown repair totals are handed to a person rather than estimated.

## Review preparation

Be ready to explain the state passed between graph nodes, the structured extraction schema, the scheduler’s no-double-booking rule, the difference between transactional and conversational data, and why urgent/ambiguous cases are handed to a human.
