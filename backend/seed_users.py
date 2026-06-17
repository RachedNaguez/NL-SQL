"""Seed database with test users for all roles."""

import uuid
from nlsql.auth import init_auth_db, get_auth_session, User, UserRole, hash_password
from nlsql.permissions import set_user_customer_id

USERS = [
    {"username": "admin", "password": "admin123", "role": UserRole.ADMIN, "customer_id": None},
    {"username": "alice", "password": "alice123", "role": UserRole.VIEWER, "customer_id": "1"},
    {"username": "bob", "password": "bob123", "role": UserRole.VIEWER, "customer_id": "2"},
    {"username": "analyst", "password": "analyst123", "role": UserRole.ANALYST, "customer_id": None},
    {"username": "editor", "password": "editor123", "role": UserRole.EDITOR, "customer_id": None},
]


def seed():
    init_auth_db()
    db = get_auth_session()
    try:
        for u in USERS:
            existing = db.query(User).filter(User.username == u["username"]).first()
            if existing:
                print(f"  {u['username']}: exists, skipping")
                continue
            user = User(
                id=str(uuid.uuid4()),
                username=u["username"],
                password_hash=hash_password(u["password"]),
                role=u["role"],
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            if u["customer_id"]:
                set_user_customer_id(user.id, u["customer_id"])
            print(f"  {u['username']}: created (role={u['role']}, customer={u['customer_id']})")
        print("\nDone!")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
