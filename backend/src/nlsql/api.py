import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from nlsql.auth import (
    TokenResponse,
    User,
    UserResponse,
    UserRole,
    create_access_token,
    get_auth_session,
    hash_password,
    init_auth_db,
    require_auth,
    require_permission,
    verify_password,
)
from nlsql.chat import ChatManager, Message
from nlsql.config import settings
from nlsql.permissions import (
    ROLE_CONFIGS,
    get_user_customer_id,
    set_user_customer_id,
)
from nlsql.schema import introspect_schema


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_auth_db()
    app.state.manager = ChatManager()
    _create_default_admin()
    yield


def _create_default_admin():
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
    finally:
        db.close()


app = FastAPI(title="NL-SQL API", version="0.2.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str = "viewer"


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    db_url: str | None = None


class ConnectRequest(BaseModel):
    db_url: str


class MessageResponse(BaseModel):
    role: str
    content: str
    sql: str | None = None
    columns: list[str] | None = None
    rows: list[tuple] | None = None
    error: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    message: MessageResponse


# ── Auth Endpoints ──────────────────────────────────────────────


@app.post("/api/auth/register", response_model=UserResponse)
def register(req: RegisterRequest):
    db = get_auth_session()
    try:
        existing = db.query(User).filter(User.username == req.username).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")

        try:
            role = UserRole(req.role)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid role. Must be one of: {[r.value for r in UserRole]}",
            )

        user = User(
            id=str(uuid.uuid4()),
            username=req.username,
            password_hash=hash_password(req.password),
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return UserResponse(
            id=user.id, username=user.username, role=user.role, is_active=user.is_active
        )
    finally:
        db.close()


@app.post("/api/auth/login", response_model=TokenResponse)
def login(req: LoginRequest):
    db = get_auth_session()
    try:
        user = db.query(User).filter(User.username == req.username).first()
        if not user or not verify_password(req.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account disabled")

        token = create_access_token(user.id, user.username, user.role)
        return TokenResponse(
            access_token=token,
            user_id=user.id,
            username=user.username,
            role=user.role,
        )
    finally:
        db.close()


@app.get("/api/auth/me", response_model=UserResponse)
def get_me(user: dict = Depends(require_auth)):
    return UserResponse(
        id=user["id"],
        username=user["username"],
        role=user["role"].value,
        is_active=True,
    )


@app.get("/api/auth/users", response_model=list[UserResponse])
def list_users(user: dict = Depends(require_permission("schema"))):
    db = get_auth_session()
    try:
        users = db.query(User).all()
        return [
            UserResponse(id=u.id, username=u.username, role=u.role, is_active=u.is_active)
            for u in users
        ]
    finally:
        db.close()


# ── Health ──────────────────────────────────────────────────────


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/providers")
def list_providers():
    return {"providers": ["openai", "claude", "gemini", "groq"]}


# ── Admin: User-Customer Links ─────────────────────────────────


class LinkRequest(BaseModel):
    user_id: str
    customer_id: str


@app.post("/api/admin/link")
def link_user_customer(
    req: LinkRequest,
    admin: dict = Depends(require_permission("schema")),
):
    set_user_customer_id(req.user_id, req.customer_id)
    return {"status": "linked", "user_id": req.user_id, "customer_id": req.customer_id}


@app.get("/api/admin/link/{user_id}")
def get_link(user_id: str, admin: dict = Depends(require_permission("schema"))):
    cid = get_user_customer_id(user_id)
    return {"user_id": user_id, "customer_id": cid}


@app.get("/api/admin/roles")
def list_roles(admin: dict = Depends(require_permission("schema"))):
    result = {}
    for name, config in ROLE_CONFIGS.items():
        result[name] = {
            "tables": [
                {
                    "table": r.table,
                    "actions": [a.value for a in r.actions],
                    "owner_field": r.owner_field,
                }
                for r in config.tables
            ]
        }
    return result


# ── Database ────────────────────────────────────────────────────


@app.post("/api/connect")
def connect_db(req: ConnectRequest, user: dict = Depends(require_auth)):
    if not user["permissions"].get("schema"):
        raise HTTPException(status_code=403, detail="Schema access denied for your role")
    try:
        schema = introspect_schema(req.db_url)
        allowed = user.get("allowed_tables", list(schema.keys()))
        filtered = {t: v for t, v in schema.items() if t in allowed}
        return {"status": "connected", "tables": list(filtered.keys()), "schema": filtered}
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Chat ────────────────────────────────────────────────────────


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest, user: dict = Depends(require_auth)):
    manager: ChatManager = app.state.manager

    if req.session_id:
        session = manager.get_session(req.session_id)
        if not session:
            session = manager.create_session(db_url=req.db_url, user_id=user["id"])
    else:
        session = manager.create_session(db_url=req.db_url, user_id=user["id"])

    msg: Message = manager.send_message(
        session.id, req.message, user_context=user
    )

    return ChatResponse(
        session_id=session.id,
        message=MessageResponse(
            role=msg.role,
            content=msg.content,
            sql=msg.sql,
            columns=msg.columns,
            rows=msg.rows,
            error=msg.error,
        ),
    )


@app.get("/api/sessions")
def list_sessions(user: dict = Depends(require_auth)):
    manager: ChatManager = app.state.manager
    return {"sessions": manager.list_sessions(user_id=user["id"])}


@app.get("/api/sessions/{session_id}")
def get_session(session_id: str, user: dict = Depends(require_auth)):
    manager: ChatManager = app.state.manager
    session = manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    return {
        "id": session.id,
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "sql": m.sql,
                "columns": m.columns,
                "rows": m.rows,
                "error": m.error,
            }
            for m in session.messages
        ],
    }


@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: str, user: dict = Depends(require_auth)):
    manager: ChatManager = app.state.manager
    deleted = manager.delete_session(session_id, user_id=user["id"])
    return {"deleted": deleted}


class RenameRequest(BaseModel):
    name: str


@app.patch("/api/sessions/{session_id}")
def rename_session(session_id: str, req: RenameRequest, user: dict = Depends(require_auth)):
    manager: ChatManager = app.state.manager
    renamed = manager.rename_session(session_id, req.name, user_id=user["id"])
    if not renamed:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"renamed": True}


# ── WebSocket ───────────────────────────────────────────────────


@app.websocket("/ws/chat")
async def websocket_chat(ws: WebSocket):
    await ws.accept()
    manager: ChatManager = app.state.manager
    session = manager.create_session()

    try:
        while True:
            data = await ws.receive_json()
            message = data.get("message", "")
            if not message:
                await ws.send_json({"type": "error", "data": "Empty message"})
                continue

            msg = manager.send_message(session.id, message)

            if msg.error:
                await ws.send_json({"type": "error", "data": msg.error})
            if msg.sql:
                await ws.send_json({"type": "sql", "data": msg.sql})
            if msg.columns and msg.rows:
                await ws.send_json(
                    {
                        "type": "result",
                        "data": {
                            "columns": msg.columns,
                            "rows": [list(r) for r in msg.rows],
                            "count": len(msg.rows),
                        },
                    }
                )
            if msg.content:
                await ws.send_json({"type": "answer", "data": msg.content})

    except WebSocketDisconnect:
        pass
