# Mechanistic interpretability of governed text-to-SQL decisions

[![Steering changed unrelated predictions. Seed 11 18 changes, Seed 29 49 changes, Seed 47 2 changes. Effects varied by training seed. Keep permission checks in the compiler.](story.png)](open_weights/)

[Open-weight intervention study](open_weights/) · On SmolLM2-135M, a sparse intervention changed two of 16 denied answers in each of three runs. Negative held-out variance explained limits the interpretation. The experiment uses SAELens and a TransformerLens HookPoint and runs separately from the SQL classifier.

**Does feature steering generalize across wording?** Four new phrasings of 60 synthetic questions produced 218, 181 and 230 correct classifications out of 240 for seeds 11, 29 and 47. Before intervention, the weakest model missed 5 of 48 required denials. No queries were executed.

Clamping the selected sparse feature shifted the gross-minus-net margin more than the 95th percentile of 64 norm-matched random directions in each run. Among 24 net prompts, the final prediction was gross on 0, 1 and 0 respectively. The clamp also changed **18, 49 and 2 unrelated predictions**. Keep role checks in the compiler.

[Results](paraphrase.json) · [Experiment](paraphrase.py). Clone [the platform](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/tree/ef7425e) beside this repository, install its acceleration requirements and run `python paraphrase.py > observed.json`. The training vocabulary maps novel words to a shared unknown token. These are generated variants, so they cannot establish accuracy on independent human questions.

**Can a sparse feature change the selected revenue metric?** Steering moved the classifier toward gross revenue, yet none of six paired net examples switched to gross. In one run seven unrelated predictions changed. The compiler still controls SQL execution.

[Research design and findings](RESEARCH.md) · [Recorded results](research-results.json) · [Experiment code](research_cases.py) · [Research capabilities](CAPABILITIES.md)

## My engineering decisions

- **Design** — I designed a boundary between interpreting a revenue question and authorizing the SQL it produces.
- **Implementation** — I implemented [metric and permission checks](semantic.py) and [tested classifier behavior across paraphrases](paraphrase.py).
- **AI assistance** — I used AI to help develop the synthetic text-to-SQL prototype.
- **What failed** — Steering one feature changed 18, 49 and 2 unrelated predictions across three seeds. I kept permission checks in the compiler.
- **Before production** — I’d enforce the same restrictions in the database and compare generated totals with approved reports for each role.

## Why the compiler retains authority over the model

| Evidence | What to inspect |
|---|---|
| Source code | [Semantic compiler](semantic.py) and [SQL fixtures](fixture.sql) |
| Reproducible experiment | [Run the comparison](evidence.py) and inspect its [recorded output](evidence.json). |
| Baseline | A constant majority label gets 12/60. The three recorded neural runs get 58, 42 and 60 correct on the same 60 template variants. |
| Measured failure | The weakest run makes 18 errors. The compiler correctly asks for clarification on “revenue” and refuses a support user’s net revenue query. |
| Architectural decision | Use the learned label as a proposal only. Resolve tenant and role in application code and bind query values before execution. |
| Deployment evidence | [Local startup test](test_evidence.py) and [GitHub Actions runs](https://github.com/umairmoinuddin/governed-text-to-sql/actions/workflows/check.yml?query=branch%3Amain). No production deployment is claimed. |

<details>
<summary>Reproduce the result with Python 3.12 and the standard library</summary>

```sh
python evidence.py
python -m unittest -v test_evidence
```

Run the compiler against SQLite and rescore saved decisions. The experiment checks label ordering against [generated cases](research_cases.py). It does not retrain the transformer.

The test copies only the listed source files and fixtures into a temporary directory, starts a separate Python process with site packages disabled and compares its output with the recorded JSON. Local SQLite only. The check returns $320 gross and $290 net for Atlas and exercises two refusal paths. A Snowflake deployment remains unverified.

</details>

## Mechanistic interpretability and post-training

[Constitutional DPO and sparse autoencoders](https://github.com/umairmoinuddin/applied-ai-evaluation-platform/blob/main/acceleration/POST_TRAINING.md) address different questions. Can explicit rules improve role and ambiguity decisions? Can a learned feature change a metric prediction? **Reinforcement fine-tuning** uses the compiler’s labels as reward. The SQL compiler remains responsible for tenant and role checks.

## Tenant-aware text-to-SQL for revenue questions

Atlas has 320 USD in gross revenue and 290 USD in net revenue. When a user asks for “revenue,” either answer could be misleading. I require an explicit metric and take the tenant from the session before compiling a parameterized query.

![Gross revenue is 320 USD and net revenue is 290 USD](preview.png)

The [compiler](semantic.py) handles four metrics. The [tests](test_semantic.py) check totals for two tenants, role restrictions and unsupported requests.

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

## Project notes

An independent prototype by [Umair Moinuddin](https://github.com/umairmoinuddin) using synthetic data. [Implementation background](ORIGIN.md)
