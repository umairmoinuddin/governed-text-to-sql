"""Constrained question compiler with an explicit semantic layer."""

import re
import sqlite3
from pathlib import Path
from dataclasses import dataclass

METRICS = {
    "net revenue": "SUM(gross_usd - refund_usd)",
    "gross revenue": "SUM(gross_usd)",
    "refunds": "SUM(refund_usd)",
    "order count": "COUNT(*)",
}
ROLES = {"analyst": set(METRICS), "support": {"order count", "refunds"}}


@dataclass(frozen=True)
class Context:
    tenant: str
    role: str


def compile_query(question, context, dialect="sqlite"):
    if dialect not in ("sqlite", "snowflake"):
        raise ValueError("Unknown target")
    if context.tenant not in ("atlas", "cedar") or context.role not in ROLES:
        raise PermissionError("No scope")
    clean = " ".join(question.lower().split()).removesuffix("?")
    match = re.fullmatch(
        r"(?:show |what is )?(net revenue|gross revenue|refunds|order count)( by region)?(?: in (east|west))?",
        clean,
    )
    if not match:
        raise ValueError(
            "Specify net revenue, gross revenue, refunds or order count. Optionally group by region or filter east/west."
        )
    metric, group, region = match.groups()
    if metric not in ROLES[context.role]:
        raise PermissionError("Metric unavailable")
    marker = "?" if dialect == "sqlite" else "%s"
    sql = (
        "SELECT "
        + ("region, " if group else "")
        + METRICS[metric]
        + " AS metric_value FROM demo_orders WHERE tenant = "
        + marker
    )
    args = [context.tenant]
    if region:
        sql += " AND region = " + marker
        args.append(region)
    if group:
        sql += " GROUP BY region ORDER BY region"
    return sql + " LIMIT 20", tuple(args)


def fixture():
    db = sqlite3.connect(":memory:")
    db.executescript(Path(__file__).with_name("fixture.sql").read_text())
    db.execute("PRAGMA query_only = ON")
    return db


def ask(db, question, context):
    sql, args = compile_query(question, context)
    return db.execute(sql, args).fetchall()


if __name__ == "__main__":
    db = fixture()
    for q in [
        "show net revenue by region",
        "refunds in west",
        "revenue",
        "gross revenue for cedar",
    ]:
        for role in ("analyst", "support"):
            ctx = Context("atlas", role)
            try:
                print(q, role, ask(db, q, ctx), compile_query(q, ctx, "snowflake"))
            except (PermissionError, ValueError) as e:
                print(q, role, str(e))
    db.close()
