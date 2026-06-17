from datetime import UTC, datetime, timedelta
from enum import StrEnum

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlalchemy import Boolean, Column, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from nlsql.config import settings

SECRET_KEY = "nlsql-secret-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

security = HTTPBearer(auto_error=False)
Base = declarative_base()


class UserRole(StrEnum):
    VIEWER = "viewer"
    ANALYST = "analyst"
    EDITOR = "editor"
    ADMIN = "admin"


ROLE_PERMISSIONS = {
    UserRole.VIEWER: {"read": True, "write": False, "schema": False, "ddl": False},
    UserRole.ANALYST: {"read": True, "write": False, "schema": True, "ddl": False},
    UserRole.EDITOR: {"read": True, "write": True, "schema": True, "ddl": False},
    UserRole.ADMIN: {"read": True, "write": True, "schema": True, "ddl": True},
}

ROLE_TABLE_ACCESS = {
    UserRole.VIEWER: ["products", "orders"],
    UserRole.ANALYST: ["customers", "products", "orders", "order_items"],
    UserRole.EDITOR: ["customers", "products", "orders", "order_items"],
    UserRole.ADMIN: ["customers", "products", "orders", "order_items"],
}


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default=UserRole.VIEWER)
    is_active = Column(Boolean, default=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    role: str


class UserResponse(BaseModel):
    id: str
    username: str
    role: str
    is_active: bool


def get_auth_engine():
    return create_engine(settings.database_url)


def init_auth_db():
    engine = get_auth_engine()
    Base.metadata.create_all(engine)
    from nlsql.permissions import Base as PermBase

    PermBase.metadata.create_all(engine)
    return engine


def get_auth_session():
    engine = get_auth_engine()
    session_local = sessionmaker(bind=engine)
    return session_local()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_access_token(user_id: str, username: str, role: str) -> str:
    expire = datetime.now(UTC) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {
        "sub": user_id,
        "username": username,
        "role": role,
        "exp": expire,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> dict | None:
    if credentials is None:
        return None
    payload = decode_token(credentials.credentials)
    db = get_auth_session()
    try:
        user = db.query(User).filter(User.id == payload["sub"]).first()
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive",
            )

        from nlsql.permissions import get_user_customer_id

        customer_id = get_user_customer_id(user.id)

        return {
            "id": user.id,
            "username": user.username,
            "role": UserRole(user.role),
            "permissions": ROLE_PERMISSIONS[UserRole(user.role)],
            "allowed_tables": ROLE_TABLE_ACCESS[UserRole(user.role)],
            "customer_id": customer_id,
        }
    finally:
        db.close()


def require_auth(user: dict | None = Depends(get_current_user)) -> dict:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return user


def require_permission(permission: str):
    def checker(user: dict = Depends(require_auth)):
        if not user["permissions"].get(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission}",
            )
        return user
    return checker
