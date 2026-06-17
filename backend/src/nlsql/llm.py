from langchain_core.language_models import BaseChatModel

from nlsql.config import LLMProvider, settings


def get_llm() -> BaseChatModel:
    provider = settings.llm_provider
    key = settings.get_api_key()

    if provider == LLMProvider.OPENAI:
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(api_key=key, model="gpt-4o", temperature=0)

    if provider == LLMProvider.CLAUDE:
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(api_key=key, model="claude-sonnet-4-20250514", temperature=0)

    if provider == LLMProvider.GEMINI:
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(api_key=key, model="gemini-2.0-flash", temperature=0)

    if provider == LLMProvider.GROQ:
        from langchain_groq import ChatGroq

        return ChatGroq(api_key=key, model="llama-3.3-70b-versatile", temperature=0)

    raise ValueError(f"Unknown provider: {provider}")
