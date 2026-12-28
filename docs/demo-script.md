# Three-minute demo plan

**0:00–0:25 — Scenario and flow:** 10 visits tomorrow, 3 technicians and 4 waiting customers. Show the LangGraph nodes and conditional routes.

**0:25–1:10 — Normal path:** run `python -m src.demo`; show IVR options, one confirmation, structured detail JSON and schedule allocation.

**1:10–1:55 — Edge cases:** show wrong key, no answer, contradiction after pressing 1, vague time, full slot and burning smell. Explain the one-line handoff reason for each.

**1:55–2:25 — RAG and databases:** ask the unknown repair-cost question; show that the system does not invent a quote. Show PostgreSQL schema/query and MongoDB handoff query.

**2:25–3:00 — Tests and tracing:** run `python -m unittest discover -s tests -v`, open LangSmith, and show one successful and one handoff trace generated from this run.
