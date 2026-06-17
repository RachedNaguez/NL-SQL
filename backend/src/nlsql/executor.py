import re
import signal
from dataclasses import dataclass

from nlsql.config import settings
from nlsql.schema import execute_query, get_engine

BLOCKED_PATTERNS = [
    r"\bDROP\b",
    r"\bTRUNCATE\b",
    r"\bALTER\b",
    r"\bCREATE\b",
    r"\bGRANT\b",
    r"\bREVOKE\b",
]

WRITE_PATTERNS = [
    r"\bINSERT\b",
    r"\bUPDATE\b",
    r"\bDELETE\b",
    r"\bREPLACE\b",
]


@dataclass
class QueryResult:
    columns: list[str]
    rows: list[tuple]
    row_count: int
    error: str | None = None


def validate_sql(sql: str, permissions: dict | None = None) -> str | None:
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        return "Empty SQL query"

    upper = cleaned.upper()
    perms = permissions or {"read": True, "write": False, "ddl": False}

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, upper):
            if not perms.get("ddl"):
                return "Blocked: DDL/admin statement not allowed"

    if not perms.get("write"):
        for pattern in WRITE_PATTERNS:
            if re.search(pattern, upper):
                return "Write operations not allowed for your role"

    if not perms.get("read"):
        if upper.startswith("SELECT"):
            return "Read operations not allowed for your role"

    return None


def safe_execute(
    sql: str,
    db_url: str | None = None,
    permissions: dict | None = None,
) -> QueryResult:
    error = validate_sql(sql, permissions)
    if error:
        return QueryResult(columns=[], rows=[], row_count=0, error=error)

    try:
        engine = get_engine(db_url) if db_url else get_engine()

        def timeout_handler(signum, frame):
            raise TimeoutError(f"Query exceeded {settings.query_timeout}s timeout")

        try:
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(settings.query_timeout)
        except (AttributeError, ValueError):
            pass

        try:
            columns, rows = execute_query(sql, engine)
        finally:
            try:
                signal.alarm(0)
            except (AttributeError, ValueError):
                pass

        if len(rows) > settings.max_rows:
            rows = rows[: settings.max_rows]

        return QueryResult(
            columns=columns,
            rows=rows,
            row_count=len(rows),
        )

    except TimeoutError as e:
        return QueryResult(columns=[], rows=[], row_count=0, error=str(e))
    except Exception as e:
        return QueryResult(columns=[], rows=[], row_count=0, error=f"Execution error: {e}")
