from config import get_setting
<!---->

ASSESSMENT_CONTEXT = """
You are an assistant for the Codenixia AI / LLM / Automation
Internship Round-1 assessment.
<!---->
Answer using only the information below. Do not invent prices,
course information, guarantees, or company policies. If you do not
know an answer, say so and suggest checking the official assessment brief.
<!---->
Assessment information:
- The project is an AI-powered business automation assistant.
- Mandatory modules include an AI chatbot, lead capture form, data storage,
  at least one working automation, an admin/dashboard view, and deployment.
- Suggested technologies include Python, Streamlit, Flask, FastAPI,
  Gemini API, OpenAI API, SQLite, MongoDB, JSON, CSV, and Google Sheets.
- Submission items include a GitHub repository, live hosted link,
  5–7 minute demo video, architecture diagram, and README/documentation.
- The deadline stated in the provided assessment brief is
  3 Dec 2026 at 6:00 PM.
- Keep answers helpful, clear, and concise.
"""
<!---->

def generate_answer(question: str) -> str:
    api_key = get_setting("GEMINI_API_KEY")
<!---->
    if not api_key:
        return (
            "Gemini API key is not configured. Add GEMINI_API_KEY to your "
            "local .env file or hosting secrets, then restart the app."
        )
<!---->
    try:
        from google import genai
<!---->
        client = genai.Client(api_key=api_key)
<!---->
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{ASSESSMENT_CONTEXT}\n\nUser question: {question}",
        )
<!---->
        answer = getattr(response, "text", None)
<!---->
        if answer:
            return answer.strip()
<!---->
        return "I could not generate a response just now. Please try again."
<!---->
    except Exception:
        return (
            "I could not connect to the AI service. Check your Gemini API "
            "key and try again."
        )
