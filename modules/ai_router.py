import streamlit as st
from google import genai
from google.genai import types
from openai import OpenAI
from anthropic import Anthropic


def get_secret_key(provider):
    secrets_map = {
        "Gemini": "GEMINI_API_KEY",
        "OpenAI": "OPENAI_API_KEY",
        "Claude": "ANTHROPIC_API_KEY",
    }

    key_name = secrets_map.get(provider, "")

    if not key_name:
        return ""

    try:
        return st.secrets.get(key_name, "")
    except Exception:
        return ""


def resolve_api_key(provider, api_key=None):
    key = (api_key or "").strip()

    if not key:
        key = get_secret_key(provider)

    if not key:
        raise ValueError(
            f"API Key {provider} belum tersedia. "
            "Masukkan API Key terlebih dahulu."
        )

    return key


def generate_with_gemini(prompt, model, api_key):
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


def generate_with_openai(prompt, model, api_key):
    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=model,
        input=prompt
    )

    return response.output_text


def generate_with_claude(prompt, model, api_key):
    client = Anthropic(api_key=api_key)

    response = client.messages.create(
        model=model,
        max_tokens=16000,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return "".join(
        block.text
        for block in response.content
        if block.type == "text"
    )


def generate_content(
    prompt,
    provider="Gemini",
    model=None,
    api_key=None
):
    key = resolve_api_key(provider, api_key)

    if not model:
        raise ValueError("Nama model belum diisi.")

    if provider == "Gemini":
        return generate_with_gemini(
            prompt, model, key
        )

    elif provider == "OpenAI":
        return generate_with_openai(
            prompt, model, key
        )

    elif provider == "Claude":
        return generate_with_claude(
            prompt, model, key
        )

    else:
        raise ValueError(
            "Penyedia AI tidak dikenal."
    )
