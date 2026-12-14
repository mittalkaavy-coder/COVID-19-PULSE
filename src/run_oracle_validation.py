"""Run Oracle validation and execute sql/02_analytical_queries.sql when env vars are set."""

import os
from datetime import datetime, timezone
from pathlib import Path

import oracledb

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SQL_FILE = PROJECT_ROOT / "sql" / "02_analytical_queries.sql"
LOG_FILE = PROJECT_ROOT / "reports" / "oracle_validation_log.md"


def split_sql_statements(sql_text: str) -> list[str]:
    statements: list[str] = []
    current: list[str] = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or not stripped:
            continue
        current.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(current).rstrip(";")
            statements.append(stmt)
            current = []
    return statements


def main() -> None:
    user = os.environ.get("ORACLE_USER")
    password = os.environ.get("ORACLE_PASSWORD")
    dsn = os.environ.get("ORACLE_DSN")

    if not all([user, password, dsn]):
        raise RuntimeError(
            "ORACLE_USER, ORACLE_PASSWORD, and ORACLE_DSN must be set in environment."
        )

    connection = oracledb.connect(user=user, password=password, dsn=dsn)
    try:
        cursor = connection.cursor()
        lines = [
            "# Oracle Execution and Validation Log",
            "",
            f"- Executed at (UTC): {datetime.now(timezone.utc).isoformat()}",
            "- Connection target: Configured via environment variables (redacted)",
            "",
            "## Table Row Counts",
        ]

        for table in ("DIM_COUNTRY", "DIM_DATE", "FACT_COVID_DAILY"):
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            lines.append(f"- `{table}`: {count} rows")

        statements = split_sql_statements(SQL_FILE.read_text(encoding="utf-8"))
        lines.append("")
        lines.append("## Analytical Query Execution Summary")
        for idx, stmt in enumerate(statements, start=1):
            cursor.execute(stmt)
            rows = cursor.fetchall()
            cols = [desc[0] for desc in cursor.description]
            lines.append(f"### Query {idx}")
            lines.append(f"- Columns: {', '.join(cols)}")
            lines.append(f"- Rows returned: {len(rows)}")
            if rows:
                lines.append("- Sample first row: " + ", ".join(str(v) for v in rows[0]))
            lines.append("")

        LOG_FILE.write_text("\n".join(lines), encoding="utf-8")
        print(f"Oracle validation log written to {LOG_FILE}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
