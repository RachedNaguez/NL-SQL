from sqlalchemy import create_engine, inspect, text

from nlsql.config import settings


def get_engine(url: str | None = None):
    db_url = url or settings.database_url
    return create_engine(db_url)


def introspect_schema(engine=None) -> dict:
    engine = engine or get_engine()
    inspector = inspect(engine)
    schema = {}

    for table_name in inspector.get_table_names():
        columns = []
        for col in inspector.get_columns(table_name):
            columns.append({
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col.get("nullable", True),
                "default": str(col.get("default", "")) if col.get("default") else None,
            })

        pk = inspector.get_pk_constraint(table_name)
        fks = inspector.get_foreign_keys(table_name)

        schema[table_name] = {
            "columns": columns,
            "primary_key": pk.get("constrained_columns", []) if pk else [],
            "foreign_keys": [
                {
                    "columns": fk["constrained_columns"],
                    "references_table": fk["referred_table"],
                    "references_columns": fk["referred_columns"],
                }
                for fk in fks
            ],
        }

    return schema


def schema_to_text(schema: dict) -> str:
    lines = []
    for table, info in schema.items():
        cols = ", ".join(
            f"{c['name']} {c['type']}"
            + (" PK" if c["name"] in info["primary_key"] else "")
            + (" NOT NULL" if not c["nullable"] else "")
            for c in info["columns"]
        )
        lines.append(f"TABLE {table} ({cols})")

        for fk in info["foreign_keys"]:
            lines.append(
                f"  FK: {', '.join(fk['columns'])} -> "
                f"{fk['references_table']}({', '.join(fk['references_columns'])})"
            )

    return "\n".join(lines)


def execute_query(sql: str, engine=None) -> tuple[list[str], list[tuple]]:
    engine = engine or get_engine()
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        columns = list(result.keys()) if result.returns_rows else []
        rows = [tuple(row) for row in result.fetchall()] if result.returns_rows else []
        return columns, rows
