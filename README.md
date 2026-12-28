# Shramii | Voice AI Agent

A mock-data implementation of the Shramii AI/ML Intern assignment. It confirms repair visits, collects appliance and visit details in Hindi/English, makes scheduling decisions, answers supported FAQs from a small knowledge base, and escalates uncertain or urgent cases.

## Assignment coverage

| Requirement | Implementation |
|---|---|
| Calling agent + keypad messages | `src/agents.py` |
| Detail collection + structured JSON | `src/agents.py`, `src/models.py` |
| Decision agent + human handoff | `src/agents.py` |
| LangGraph state and conditional routing | `src/graph.py` |
| LangChain prompt + structured model output | Optional `ChatOpenAI.with_structured_output` in `src/agents.py` |
| FAQ/price RAG with unknown-answer handoff | `src/knowledge.py`, `data/faq_prices.json` |
| PostgreSQL schema + schedule query + no double booking | `sql/schema.sql` |
| MongoDB transcripts/extractions/decision logs | `src/persistence.py`, `docs/mongodb-demo.js` |
| Eight required scenarios | `tests/test_assignment_cases.py`, `src/demo.py` |
| Ten Hindi/English JSONL samples | `data/extraction_examples.jsonl` |
| Integration design + flow diagram | `docs/integration-design.md`, `docs/architecture.md` |
| Three-minute demo and LangSmith steps | `docs/demo-script.md`, `docs/langsmith-traces.md` |

## Windows CMD setup

```bat
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m src.demo
python -m unittest discover -s tests -v
```

The deterministic extraction fallback and text simulation run without a telephony account. All customer data is synthetic and no calls are placed.

## Database setup

1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Start the database services:

```bat
docker compose up -d
```

4. Apply the schema and seed mock records:

```bat
python -m src.init_postgres
python -m src.seed_postgres
```

PostgreSQL stores relational and transactional entities (customers, visits, technicians, waiting list, keypad responses and final schedule). MongoDB stores evolving conversation records (transcripts, extracted JSON and decision logs). PostgreSQL's GiST exclusion constraint prevents overlapping time ranges for the same technician.

## Model configuration

Without `OPENAI_API_KEY`, the app uses a deterministic extractor so the demo is reproducible. To enable LangChain model extraction, set `OPENAI_API_KEY` and optionally `OPENAI_MODEL=gpt-4o-mini` in `.env`. The safety-critical rules for burning smell, smoke, sparking, vague time and availability contradiction are checked even when an LLM is enabled.

## LangSmith

Set `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` and `LANGSMITH_PROJECT=shramii-voice-agent` in `.env`, then run the demo. LangChain/LangGraph tracing is automatically picked up by the environment. In LangSmith, select a successful confirmation run and a failed/handoff run, inspect the node sequence and share both actual trace URLs. Do not use fabricated trace links.

## Scheduling rules

- Only explicit customer confirmations can proceed to automatic scheduling.
- Cancellations release their assigned technician/time slot; waiting-list customers can take released slots.
- A full requested slot is not silently changed. It is routed to availability review.
- No answer and invalid keypad input are persisted and sent for follow-up.
- Contradictions, vague times and urgent safety signals go to a human.
- A do-not-call request is stored and suppresses future outbound calls.

## Known boundary

This assignment accepts text simulation. Production telephony, speech-to-text, real booking-platform APIs, consent workflows and hosted LangSmith share links require external accounts and credentials. Those are described but are not falsely represented as completed external integrations.
