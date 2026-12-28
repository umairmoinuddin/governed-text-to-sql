"""Optional integration. Requires a dedicated named Snowflake connection."""

from semantic import Context, compile_query
from pathlib import Path
import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--connection", required=True)
    args = parser.parse_args()
    import snowflake.connector

    with snowflake.connector.connect(
        connection_name=args.connection,
        paramstyle="pyformat",
        session_parameters={
            "QUERY_TAG": "governed-text-to-sql-demo",
            "STATEMENT_TIMEOUT_IN_SECONDS": 30,
        },
    ) as conn:
        with conn.cursor() as cur:
            for statement in (
                Path(__file__).with_name("fixture.sql").read_text().split(";")
            ):
                if statement.strip():
                    cur.execute(statement)
            for tenant, expected in [("atlas", 290), ("cedar", 1100)]:
                sql, params = compile_query(
                    "net revenue", Context(tenant, "analyst"), "snowflake"
                )
                rows = cur.execute(sql, params).fetchall()
                if rows != [(expected,)]:
                    raise RuntimeError("Unexpected total")
                print(tenant, rows, cur.sfqid)
