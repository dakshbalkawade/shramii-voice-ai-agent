# Test scenario results

The following results are produced by the deterministic mock-data demo and covered by automated tests.

| Case | Input | Expected system behaviour | Result |
|---|---|---|---|
| 1 | Customer presses 7 | Mark invalid keypad response; retry/follow up | Pass |
| 2 | Customer does not answer | Save no-answer response; follow up | Pass |
| 3 | Presses 1, then says they will not be home | Spoken contradiction overrides keypad confirmation; human handoff | Pass |
| 4 | “Come sometime after lunch, maybe” | Do not invent an exact time; human handoff | Pass |
| 5 | Requests a slot occupied for all technicians | Do not silently move the customer; human handoff / availability review | Pass |
| 6 | Reports burning smell | Mark urgent; immediate human handoff | Pass |
| 7 | Asks unknown total repair cost | Say verified answer is unavailable; human handoff | Pass |
| 8 | Says “Do not call me again” | Persist opt-out outcome and suppress future calls | Pass |

The scheduler also has an automated test showing that a cancelled technician slot is offered to a waiting-list customer. The tests use synthetic records only.
