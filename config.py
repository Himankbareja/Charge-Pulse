import os

from dotenv import load_dotenv

load_dotenv()


def _get_secret(name: str) -> str:
    value = os.getenv(name)
    if value:
        return value

    try:
        import streamlit as st

        return str(st.secrets.get(name, ""))
    except Exception:
        # Streamlit secrets are unavailable during local scripts and tests.
        return ""


GEMINI_API_KEY = _get_secret("GEMINI_API_KEY")
OPENCHARGEMAP_API_KEY = _get_secret("OPENCHARGEMAP_API_KEY")
