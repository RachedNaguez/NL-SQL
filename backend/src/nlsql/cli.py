import uuid

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from nlsql.auth import (
    ROLE_PERMISSIONS,
    ROLE_TABLE_ACCESS,
    User,
    UserRole,
    get_auth_session,
    hash_password,
    init_auth_db,
    verify_password,
)
from nlsql.chat import ChatManager
from nlsql.config import settings
from nlsql.permissions import (
    ROLE_CONFIGS,
    get_user_customer_id,
    set_user_customer_id,
)

app = typer.Typer(help="NL-SQL: Chat with your database using natural language")
console = Console()
manager = ChatManager()

DEFAULT_VIEWER = {
    "id": "local-viewer",
    "username": "viewer",
    "role": UserRole.VIEWER,
    "permissions": ROLE_PERMISSIONS[UserRole.VIEWER],
    "allowed_tables": ROLE_TABLE_ACCESS[UserRole.VIEWER],
    "customer_id": None,
}


def ensure_admin():
    db = get_auth_session()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                id=str(uuid.uuid4()),
                username="admin",
                password_hash=hash_password("admin123"),
                role=UserRole.ADMIN,
            )
            db.add(admin)
            db.commit()
            console.print("[dim]Default admin created (admin/admin123)[/dim]")
    finally:
        db.close()


def display_message(msg):
    if msg.role == "user":
        console.print(Panel(msg.content, title="You", border_style="blue"))
    else:
        if msg.error:
            console.print(Panel(f"[red]{msg.error}[/red]", title="Error", border_style="red"))
        if msg.sql:
            console.print(Panel(f"[yellow]{msg.sql}[/yellow]", title="SQL", border_style="yellow"))
        if msg.columns and msg.rows:
            table = Table(show_header=True)
            for col in msg.columns:
                table.add_column(col)
            for row in msg.rows[:20]:
                table.add_row(*[str(v) for v in row])
            console.print(table)
            if len(msg.rows) > 20:
                console.print(f"[dim]... and {len(msg.rows) - 20} more rows[/dim]")
        if msg.content:
            console.print(Panel(Markdown(msg.content), title="Answer", border_style="green"))


def do_login() -> dict | None:
    console.print("[bold cyan]Login[/bold cyan]")
    try:
        username = console.input("  Username: ")
        password = console.input("  Password: ", password=True)
    except (KeyboardInterrupt, EOFError):
        return None

    db = get_auth_session()
    try:
        user = db.query(User).filter(User.username == username.strip()).first()
        if not user or not verify_password(password, user.password_hash):
            console.print("[red]Invalid credentials[/red]")
            return None
        if not user.is_active:
            console.print("[red]Account disabled[/red]")
            return None

        role = UserRole(user.role)
        customer_id = get_user_customer_id(user.id)
        return {
            "id": user.id,
            "username": user.username,
            "role": role,
            "permissions": ROLE_PERMISSIONS[role],
            "allowed_tables": ROLE_TABLE_ACCESS[role],
            "customer_id": customer_id,
        }
    finally:
        db.close()


def display_role(user_ctx: dict):
    role = user_ctx["role"]
    perms = user_ctx["permissions"]
    style = {"admin": "red", "editor": "yellow", "analyst": "blue", "viewer": "dim"}.get(
        role, "dim"
    )
    flags = []
    if perms["read"]:
        flags.append("R")
    if perms["write"]:
        flags.append("W")
    if perms["schema"]:
        flags.append("S")
    if perms["ddl"]:
        flags.append("D")
    line = f"[{style}]Role: {role} [{'/'.join(flags)}][/{style}]"
    if user_ctx.get("customer_id"):
        line += f"  |  Customer: {user_ctx['customer_id']}"
    console.print(f"  {line}")


@app.command()
def chat(
    db_url: str = typer.Option(settings.database_url, help="Database URL"),
    provider: str = typer.Option(settings.llm_provider.value, help="LLM provider"),
    customer_id: str = typer.Option(None, help="Customer ID for viewer mode"),
):
    """Start interactive chat session."""
    init_auth_db()
    ensure_admin()
    settings.llm_provider = provider
    user_ctx = dict(DEFAULT_VIEWER)
    if customer_id:
        user_ctx["customer_id"] = customer_id
    session = manager.create_session(db_url=db_url, user_id=user_ctx["id"])

    cmds = (
        "[bold]login[/bold] | [bold]logout[/bold] | [bold]whoami[/bold] "
        "| [bold]roles[/bold] | [bold]link[/bold] | [bold]quit[/bold]"
    )
    console.print(
        Panel(
            f"Provider: {provider} | DB: {db_url}\nCommands: {cmds}",
            title="NL-SQL Chat",
            border_style="cyan",
        )
    )
    display_role(user_ctx)

    while True:
        try:
            color = "red" if user_ctx["role"] == UserRole.ADMIN else "blue"
            prompt = f"[bold {color}]{user_ctx['username']}> [/]"
            user_input = console.input(prompt)
        except (KeyboardInterrupt, EOFError):
            break

        cmd = user_input.strip().lower()

        if not cmd:
            continue
        if cmd in ("quit", "exit", "q"):
            break

        if cmd == "login":
            new_ctx = do_login()
            if new_ctx:
                user_ctx = new_ctx
                session = manager.create_session(db_url=db_url, user_id=user_ctx["id"])
                console.print(f"[green]Logged in as {user_ctx['username']}[/green]")
                display_role(user_ctx)
            continue

        if cmd == "logout":
            user_ctx = dict(DEFAULT_VIEWER)
            session = manager.create_session(db_url=db_url, user_id=user_ctx["id"])
            console.print("[yellow]Logged out. Back as viewer.[/yellow]")
            display_role(user_ctx)
            continue

        if cmd == "whoami":
            console.print(f"  User: [bold]{user_ctx['username']}[/bold]")
            display_role(user_ctx)
            if user_ctx.get("customer_id"):
                console.print(f"  Customer ID: {user_ctx['customer_id']}")
            continue

        if cmd == "roles":
            _display_roles()
            continue

        if cmd.startswith("link"):
            parts = cmd.split()
            if len(parts) == 1:
                console.print("[yellow]Usage: link <customer_id>[/yellow]")
                console.print("[dim]Links your user account to a customer record[/dim]")
            else:
                cid = parts[1]
                user_ctx["customer_id"] = cid
                if user_ctx["id"] != "local-viewer":
                    set_user_customer_id(user_ctx["id"], cid)
                console.print(f"[green]Linked to customer {cid}[/green]")
                display_role(user_ctx)
            continue

        with console.status("[bold green]Thinking..."):
            msg = manager.send_message(session.id, user_input, user_context=user_ctx)

        display_message(msg)

    console.print("[dim]Goodbye![/dim]")


def _display_roles():
    table = Table(title="Roles & Permissions", show_lines=True)
    table.add_column("Role", style="bold")
    table.add_column("Table")
    table.add_column("Actions")
    table.add_column("Row Filter")

    for name, config in ROLE_CONFIGS.items():
        for rule in config.tables:
            actions = ", ".join(a.value for a in rule.actions)
            owner = f"{rule.owner_field} = yours" if rule.owner_field else "all rows"
            table.add_row(name, rule.table, actions, owner)

    console.print(table)


@app.command()
def providers():
    """List available LLM providers."""
    for p in ["openai", "claude", "gemini", "groq"]:
        console.print(f"  - {p}")


if __name__ == "__main__":
    app()
