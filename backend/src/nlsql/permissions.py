from dataclasses import dataclass, field
from enum import StrEnum

from sqlalchemy import Column, String, create_engine
from sqlalchemy.orm import declarative_base

from nlsql.config import settings

Base = declarative_base()


class Action(StrEnum):
    SELECT = "select"
    INSERT = "insert"
    UPDATE = "update"
    DELETE = "delete"


@dataclass
class TableRule:
    table: str
    actions: list[Action]
    owner_field: str | None = None
    owner_param: str | None = None


@dataclass
class RoleConfig:
    name: str
    tables: list[TableRule] = field(default_factory=list)


class UserCustomerLink(Base):
    __tablename__ = "user_customer_link"
    user_id = Column(String, primary_key=True)
    customer_id = Column(String, nullable=False)


def get_default_roles() -> dict[str, RoleConfig]:
    sel = Action.SELECT
    ins = Action.INSERT
    upd = Action.UPDATE
    dlt = Action.DELETE
    return {
        "viewer": RoleConfig(
            name="viewer",
            tables=[
                TableRule(table="products", actions=[sel]),
                TableRule(
                    table="orders",
                    actions=[sel, ins, upd, dlt],
                    owner_field="customer_id",
                    owner_param="current_customer_id",
                ),
                TableRule(
                    table="order_items",
                    actions=[sel, ins, dlt],
                    owner_field="order_id",
                    owner_param="current_order_ids",
                ),
            ],
        ),
        "analyst": RoleConfig(
            name="analyst",
            tables=[
                TableRule(table="customers", actions=[sel]),
                TableRule(table="products", actions=[sel]),
                TableRule(table="orders", actions=[sel]),
                TableRule(table="order_items", actions=[sel]),
            ],
        ),
        "editor": RoleConfig(
            name="editor",
            tables=[
                TableRule(table="customers", actions=[sel]),
                TableRule(table="products", actions=[sel, upd]),
                TableRule(table="orders", actions=[sel, ins, upd]),
                TableRule(table="order_items", actions=[sel, ins, upd]),
            ],
        ),
        "admin": RoleConfig(
            name="admin",
            tables=[
                TableRule(table="customers", actions=[sel, ins, upd, dlt]),
                TableRule(table="products", actions=[sel, ins, upd, dlt]),
                TableRule(table="orders", actions=[sel, ins, upd, dlt]),
                TableRule(table="order_items", actions=[sel, ins, upd, dlt]),
            ],
        ),
    }


ROLE_CONFIGS = get_default_roles()


def get_user_customer_id(user_id: str) -> str | None:
    engine = create_engine(settings.database_url)
    from sqlalchemy.orm import sessionmaker

    session = sessionmaker(bind=engine)()
    try:
        link = session.query(UserCustomerLink).filter(
            UserCustomerLink.user_id == user_id
        ).first()
        return link.customer_id if link else None
    finally:
        session.close()


def set_user_customer_id(user_id: str, customer_id: str):
    engine = create_engine(settings.database_url)
    from sqlalchemy.orm import sessionmaker

    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    try:
        existing = session.query(UserCustomerLink).filter(
            UserCustomerLink.user_id == user_id
        ).first()
        if existing:
            existing.customer_id = customer_id
        else:
            session.add(UserCustomerLink(user_id=user_id, customer_id=customer_id))
        session.commit()
    finally:
        session.close()


def get_table_rules(role: str) -> list[TableRule]:
    config = ROLE_CONFIGS.get(role)
    return config.tables if config else []


def check_action_allowed(role: str, table: str, action: Action) -> TableRule | None:
    rules = get_table_rules(role)
    for rule in rules:
        if rule.table == table and action in rule.actions:
            return rule
    return None


def build_row_filter(rule: TableRule, customer_id: str | None) -> str | None:
    if not rule.owner_field or not customer_id:
        return None
    if rule.table == "orders" and rule.owner_field == "customer_id":
        return f"{rule.owner_field} = {customer_id}"
    return None


def build_schema_for_role(role: str, full_schema: dict) -> dict:
    allowed_tables = [r.table for r in get_table_rules(role)]
    return {t: v for t, v in full_schema.items() if t in allowed_tables}


def get_owner_filter_prompt(role: str, customer_id: str | None) -> str:
    if not customer_id:
        return ""

    rules = get_table_rules(role)
    filters = []
    for rule in rules:
        if rule.owner_field and rule.table == "orders":
            filters.append(
                f"- When querying 'orders', ALWAYS add: WHERE customer_id = {customer_id}"
            )
        elif rule.owner_field and rule.table == "order_items":
            filters.append(
                "- When querying 'order_items', only include items from orders "
                f"belonging to customer_id = {customer_id}"
            )

    if filters:
        return "\n\n## Ownership Rules (MANDATORY)\n" + "\n".join(filters)
    return ""
