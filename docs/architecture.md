# Agent workflow

```mermaid
flowchart TD
    A[Mock call / keypad] --> B[Calling Agent]
    B -->|1 confirm or 3 reschedule| C[Detail Agent]
    B -->|2 cancel / no answer / wrong key / opt out| D[Decision Agent]
    C --> E[LangChain structured extraction]
    E --> F{Urgent, vague or contradiction?}
    F -->|Yes| H[Human handoff queue]
    F -->|No| D
    D --> G[Scheduling decision]
    G --> I[PostgreSQL schedule]
    C --> J[MongoDB transcript and extracted JSON]
    D --> K[MongoDB decision log]
    L[FAQ and price list] --> M[Retriever]
    M -->|Known answer| N[Grounded customer response]
    M -->|Unknown| H
```
