import streamlit as st
from google import genai
from google.genai import types


def get_api_key(provider):
    secrets_map = {
        "Gemini": "GEMINI_API_KEY",
        "OpenAI": "OPENAI_API_KEY",
        "Claude": "ANTHROPIC_API_KEY",
    }

    key_name = secrets_map.get(provider)

    if not key_name:
        return ""

    try:
        return st.secrets.get(key_name, "")
    except Exception:
        return ""


def generate_with_gemini(prompt, model="gemini-3.5-flash-lite"):
    api_key = get_api_key("Gemini")

    if not api_key:
        raise ValueError("Gemini API Key belum diatur.")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.8,
            response_mime_type="application/json"
        )
    )

    return response.text


def generate_content(prompt, provider="Gemini", model=None):
    if provider == "Gemini":
        return generate_with_gemini(
            prompt,
            model or "gemini-3.5-flash-lite"
        )

    if provider == "OpenAI":
        raise NotImplementedError(
            "Integrasi OpenAI akan diaktifkan pada tahap berikutnya."
        )

    if provider == "Claude":
        raise NotImplementedError(
            "Integrasi Claude akan diaktifkan pada tahap berikutnya."
        )

    raise ValueError("Penyedia AI tidak dikenal.")
