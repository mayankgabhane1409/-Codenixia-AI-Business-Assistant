import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def _get_api_key() -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        try:
            import streamlit as st
            api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        except Exception:
            api_key = ""
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY nahi mili. .env file ya Streamlit Secrets mein GEMINI_API_KEY set karo."
        )
    return api_key


def generate_answer(prompt: str, business_context: str = "") -> str:
    if not prompt or not prompt.strip():
        return "Kripya apna business sawal ya task likho."

    client = genai.Client(api_key=_get_api_key())

    system_instruction = (
        "Tum ek practical AI Business Assistant ho. Strategy, operations, "
        "marketing, sales aur customer replies clear, structured aur actionable tarike se do."
    )

    full_input = prompt.strip()
    if business_context and business_context.strip():
        full_input = f"Business Context:\n{business_context.strip()}\n\nUser Request:\n{full_input}"

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=full_input,
        config={
            "system_instruction": system_instruction,
            "temperature": 0.4,
        },
    )

    return response.text or "Koi response generate nahi ho saka."
