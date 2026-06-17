from nlsql.executor import validate_sql


def test_validate_empty():
    assert validate_sql("") == "Empty SQL query"
    assert validate_sql("  ;  ") == "Empty SQL query"


def test_validate_blocked_ddl():
    assert validate_sql("DROP TABLE users") is not None
    assert validate_sql("TRUNCATE TABLE users") is not None
    assert validate_sql("ALTER TABLE users ADD col int") is not None


def test_validate_blocked_ddl_with_perms():
    perms = {"read": True, "write": True, "ddl": False}
    assert validate_sql("DROP TABLE users", perms) is not None


def test_validate_ddl_allowed():
    perms = {"read": True, "write": True, "ddl": True}
    assert validate_sql("DROP TABLE users", perms) is None


def test_validate_select_ok():
    assert validate_sql("SELECT * FROM users") is None


def test_validate_write_blocked_default():
    assert validate_sql("INSERT INTO users VALUES (1)") is not None
    assert validate_sql("DELETE FROM users") is not None


def test_validate_write_blocked_viewer():
    perms = {"read": True, "write": False, "schema": False, "ddl": False}
    assert validate_sql("INSERT INTO users VALUES (1)", perms) is not None
    assert validate_sql("DELETE FROM users", perms) is not None


def test_validate_write_allowed():
    perms = {"read": True, "write": True, "ddl": False}
    assert validate_sql("INSERT INTO users VALUES (1)", perms) is None
    assert validate_sql("DELETE FROM users WHERE id = 1", perms) is None
