# Which revenue number should an assistant return?

The question **revenue** is ambiguous. In this synthetic store, Atlas recorded 320 gross USD and refunded 30. Cedar recorded 1,400 and refunded 300. A silent choice of metric or tenant changes the answer.

## Quick start

Python 3.10+ with the standard library is sufficient for the local run.

    python3 semantic.py
    python3 -m unittest -v

| Ask as Atlas | Analyst | Support |
|---|---|---|
| net revenue by region | East 70, West 220 | Denied |
| refunds in west | 20 | 20 |
| revenue | Clarify | Clarify |
| gross revenue for cedar | Unsupported | Unsupported |

~~~mermaid
flowchart LR
 A[Trusted session context] --> B[Permission check]
 Q[Question] --> C[Full grammar match]
 C --> B
 B --> D[Allowlisted metric expression]
 D --> E[SQL with bound tenant and region]
 E --> F[Execute on fixture]
~~~

## Architecture decision

The compiler supports exactly four metrics, one grouping and two region values. The metric expression comes from code. The tenant comes from the supplied session context. Unknown words fail closed, including dates, extra tenant instructions and unrecognized regions. Read-only SQLite executes the local queries. A model could propose a structured intent upstream, but the runner accepts only the supported grammar.

Tests cover eight tenant and metric totals plus grouped answers, role restrictions, ambiguous requests, bound arguments and read-only execution. The caller supplies identity here. This is a compiler demonstration, so a real deployment must independently enforce identity, row access and least privilege in the warehouse.

## Optional Snowflake check

Use a separate test schema and an existing named connection with a small warehouse and permission to create temporary tables. Install snowflake-connector-python in an isolated environment. Running the following can consume credits.

    python3 snowflake_demo.py --connection YOUR_SANDBOX_PROFILE

The script loads [five fictional rows](fixture.sql) into a temporary session table, checks both net totals and prints the query IDs. The adapter uses connector pyformat parameters. The local regression suite exercises SQL generation and SQLite only. No live Snowflake result is claimed.

## Provenance

Independent, AI-assisted portfolio prototype inspired by the **AI Powered Text to SQL RAG Chatbot** topic in Krish Naik Academy. All examples are synthetic. The implementation contains no downloaded course code, customer records or employer assets.
