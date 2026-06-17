import pytest

from nlsql.config import LLMProvider, Settings


def test_default_settings():
    s = Settings(llm_provider="openai", openai_api_key="test-key")
    assert s.llm_provider == LLMProvider.OPENAI
    assert s.allow_write is False
    assert s.max_rows == 1000


def test_get_api_key_valid():
    s = Settings(llm_provider="openai", openai_api_key="sk-test123")
    assert s.get_api_key() == "sk-test123"


def test_get_api_key_missing():
    s = Settings(llm_provider="openai", openai_api_key="")
    with pytest.raises(ValueError, match="not configured"):
        s.get_api_key()
