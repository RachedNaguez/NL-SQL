import re
from dataclasses import dataclass, field

from langchain_core.messages import HumanMessage, SystemMessage

from nlsql.config import settings
from nlsql.executor import QueryResult, safe_execute
from nlsql.llm import get_llm
from nlsql.permissions import (
    Action,
    build_schema_for_role,
    check_action_allowed,
    get_owner_filter_prompt,
    get_table_rules,
)
from nlsql.prompts import (
    EXPLAIN_PROMPT,
    SYSTEM_PROMPT,
    WRITE_DISABLED,
    WRITE_ENABLED,
)
from nlsql.schema import introspect_schema, schema_to_text


@dataclass
class AgentResponse:
    sql: str
    result: QueryResult | None
    answer: str
    error: str | None = None


@dataclass
class ChatSession:
    session_id: str
    messages: list[dict] = field(default_factory=list)
    db_url: str | None = None


class SQLAgent:
    def __init__(self, db_url: str | None = None, user_context: dict | None = None):
        self.db_url = db_url
        self.user_context = user_context
        self.llm = get_llm()

        self.role = str(user_context.get("role", "viewer")) if user_context else "viewer"
        self.permissions = (
            user_context.get("permissions", {"read": True, "write": False, "ddl": False})
            if user_context
            else {"read": True, "write": settings.allow_write, "ddl": False}
        )
        self.customer_id = (
            user_context.get("customer_id") if user_context else None
        )
        self.schema_text = self._build_schema_text()

    def _build_schema_text(self) -> str:
        schema = introspect_schema()
        if self.user_context:
            schema = build_schema_for_role(self.role, schema)
        return schema_to_text(schema)

    def _build_system_prompt(self) -> str:
        write_perm = (
            WRITE_ENABLED if self.permissions.get("write") else WRITE_DISABLED
        )

        role_info = ""
        if self.user_context:
            role = self.user_context.get("role", "viewer")
            role_info = f"\n## Your Role: {role}\n"

            rules = get_table_rules(self.role)
            allowed = [r.table for r in rules]
            if allowed:
                role_info += f"You can only access these tables: {', '.join(allowed)}\n"

            actions_map = {}
            for r in rules:
                acts = [a.value for a in r.actions]
                actions_map[r.table] = acts
            if actions_map:
                lines = [f"  {t}: {', '.join(a)}" for t, a in actions_map.items()]
                role_info += "Allowed operations:\n" + "\n".join(lines) + "\n"

            if not self.permissions.get("write"):
                role_info += "You are in READ-ONLY mode. Only generate SELECT queries.\n"
            if not self.permissions.get("schema"):
                role_info += "Do not reveal database schema details to the user.\n"

        owner_filters = get_owner_filter_prompt(self.role, self.customer_id)

        return SYSTEM_PROMPT.format(
            schema=self.schema_text,
            max_rows=settings.max_rows,
            write_permission=write_perm,
        ) + role_info + owner_filters

    def _detect_action(self, sql: str) -> Action:
        upper = sql.strip().upper()
        if upper.startswith("INSERT"):
            return Action.INSERT
        if upper.startswith("UPDATE"):
            return Action.UPDATE
        if upper.startswith("DELETE"):
            return Action.DELETE
        return Action.SELECT

    def _detect_table(self, sql: str) -> str | None:
        upper = sql.strip().upper()
        patterns = [
            r"(?:INSERT\s+INTO|UPDATE|DELETE\s+FROM|FROM)\s+[`\"']?(\w+)[`\"']?",
        ]
        for pat in patterns:
            m = re.search(pat, upper)
            if m:
                return m.group(1).lower()
        return None

    def _validate_action(self, sql: str) -> str | None:
        action = self._detect_action(sql)
        table = self._detect_table(sql)
        if not table:
            return None

        rule = check_action_allowed(self.role, table, action)
        if not rule:
            return (
                f"Action '{action.value}' not allowed on table "
                f"'{table}' for role '{self.role}'"
            )

        if rule.owner_field:
            if action == Action.INSERT:
                return None
            if not self.customer_id:
                return (
                    f"Cannot query '{table}': no customer linked to your account. "
                    "Ask admin to link you to a customer first."
                )
            sql_upper = sql.upper()
            if "WHERE" not in sql_upper:
                return (
                    f"Must filter '{table}' by {rule.owner_field} = "
                    f"{self.customer_id}. Add a WHERE clause."
                )

        return None

    def extract_sql(self, response: str) -> str:
        cleaned = response.strip()
        if "```" in cleaned:
            match = re.search(r"```(?:sql)?\s*(.*?)```", cleaned, re.DOTALL)
            if match:
                cleaned = match.group(1).strip()
        cleaned = cleaned.rstrip(";").strip()
        return cleaned

    def nl_to_sql(self, question: str) -> str:
        messages = [
            SystemMessage(content=self._build_system_prompt()),
            HumanMessage(content=question),
        ]
        response = self.llm.invoke(messages)
        return self.extract_sql(response.content)

    def explain_result(self, sql: str, result: QueryResult) -> str:
        if result.error or result.row_count == 0:
            return result.error or "Query returned no results."

        prompt = EXPLAIN_PROMPT.format(
            sql=sql,
            columns=result.columns,
            rows=result.rows[:5],
        )
        messages = [HumanMessage(content=prompt)]
        response = self.llm.invoke(messages)
        return response.content.strip()

    def ask(self, question: str) -> AgentResponse:
        try:
            sql = self.nl_to_sql(question)
        except Exception as e:
            return AgentResponse(sql="", result=None, answer="", error=f"LLM error: {e}")

        action_error = self._validate_action(sql)
        if action_error:
            return AgentResponse(
                sql=sql, result=None, answer="", error=action_error
            )

        result = safe_execute(sql, self.db_url, self.permissions)

        if result.error:
            return AgentResponse(sql=sql, result=result, answer="", error=result.error)

        try:
            answer = self.explain_result(sql, result)
        except Exception:
            answer = f"Query returned {result.row_count} rows."

        return AgentResponse(sql=sql, result=result, answer=answer)
