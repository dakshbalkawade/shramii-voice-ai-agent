# LangSmith trace evidence

1. Add `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` and `LANGSMITH_PROJECT=shramii-voice-agent` to `.env`.
2. Run `python -m src.demo`.
3. In LangSmith, open the project and select a successful confirmation trace and a handoff trace (for example, burning smell or vague time).
4. Verify graph node sequence, inputs, outputs and decision reason.
5. Use LangSmith's Share action and add the actual URLs to the submission.

Hosted trace URLs cannot be pre-generated in this package because they belong to the user's LangSmith account. Never submit made-up links.
