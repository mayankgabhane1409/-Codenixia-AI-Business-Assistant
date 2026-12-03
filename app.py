import streamlit as st
from assistant import generate_answer

st.set_page_config(page_title="Codenixia AI Business Assistant", page_icon="💼", layout="wide")

st.title("💼 Codenixia AI Business Assistant")
st.caption("Business strategy, pitch, SOPs, aur client communication ke liye AI helper")

with st.sidebar:
    st.header("Business Context (Optional)")
    business_context = st.text_area(
        "Apne business ke baare mein likho",
        placeholder="Example: Hum B2B SaaS / agency / retail store chalate hain...",
        height=150,
    )

prompt = st.text_area(
    "Aapko kya help chahiye?",
    placeholder="Example: Naye clients laane ke liye 7-day outreach plan banao...",
    height=130,
)

if st.button("Generate Answer", type="primary"):
    with st.spinner("Response taiyar ho raha hai..."):
        try:
            answer = generate_answer(prompt=prompt, business_context=business_context)
            st.markdown("### Result")
            st.write(answer)
        except Exception as e:
            st.error(f"Error: {e}")
