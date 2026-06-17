from nlsql.sql_agent import SQLAgent


def test_extract_sql_plain():
    agent = SQLAgent.__new__(SQLAgent)
    assert agent.extract_sql("SELECT * FROM users") == "SELECT * FROM users"


def test_extract_sql_markdown():
    agent = SQLAgent.__new__(SQLAgent)
    assert agent.extract_sql("```sql\nSELECT * FROM users\n```") == "SELECT * FROM users"


def test_extract_sql_with_semicolon():
    agent = SQLAgent.__new__(SQLAgent)
    assert agent.extract_sql("SELECT * FROM users;") == "SELECT * FROM users"


def test_extract_sql_with_text():
    agent = SQLAgent.__new__(SQLAgent)
    result = agent.extract_sql("Here is the query:\n```sql\nSELECT id FROM orders\n```\nHope that helps!")
    assert result == "SELECT id FROM orders"
