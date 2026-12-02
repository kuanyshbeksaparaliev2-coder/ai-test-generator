import json
import random
from pathlib import Path
from datetime import datetime
import pandas as pd
import streamlit as st

from ai_engine import select_questions

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "questions.json"
RESULTS_PATH = BASE_DIR / "data" / "results.csv"

st.set_page_config(page_title="AI Test Generator", page_icon="🧠", layout="wide")

@st.cache_data
def load_questions():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

questions = load_questions()

st.title("🧠 AI Test Generator")
st.caption("Жасанды интеллект негізінде автоматты тест құрастыру және жауаптарды бағалау жүйесі")
st.markdown("---")

if "test_questions" not in st.session_state:
    st.session_state.test_questions = []
if "submitted" not in st.session_state:
    st.session_state.submitted = False

with st.sidebar:
    st.header("Тест параметрлері")
    student_name = st.text_input("Оқушының аты-жөні", placeholder="Мысалы: Айжан")
    topic = st.text_input("Пән немесе тақырып", value="Python программалау")
    count = st.slider("Сұрақ саны", min_value=3, max_value=10, value=5)
    difficulty = st.selectbox("Күрделілік деңгейі", ["Барлығы", "Оңай", "Орташа", "Күрделі"])
    generate = st.button("✨ Тест құрастыру", type="primary", use_container_width=True)

if generate:
    selected = select_questions(
        questions,
        topic=topic,
        count=count,
        difficulty=None if difficulty == "Барлығы" else difficulty
    )
    st.session_state.test_questions = selected
    st.session_state.submitted = False
    st.session_state.answers = {}
    if not selected:
        st.warning("Бұл тақырыпқа сәйкес сұрақ табылмады. Басқа тақырып енгізіп көріңіз.")

if st.session_state.test_questions:
    st.subheader("📋 Тест тапсырмалары")
    st.info(f"Тақырып: **{topic}** | Сұрақ саны: **{len(st.session_state.test_questions)}**")

    with st.form("quiz_form"):
        answers = {}
        for i, q in enumerate(st.session_state.test_questions, 1):
            st.markdown(f"**{i}. {q['question']}**")
            answers[q["id"]] = st.radio(
                "Жауапты таңдаңыз:",
                q["options"],
                index=None,
                key=f"answer_{q['id']}",
                label_visibility="collapsed"
            )
            st.markdown("")
        submitted = st.form_submit_button("Жауаптарды тексеру", type="primary")

    if submitted:
        st.session_state.answers = answers
        st.session_state.submitted = True

if st.session_state.get("submitted", False):
    selected = st.session_state.test_questions
    answers = st.session_state.answers
    correct = sum(1 for q in selected if answers.get(q["id"]) == q["answer"])
    total = len(selected)
    percent = round(correct / total * 100) if total else 0
    st.markdown("---")
    st.subheader("📊 Тест нәтижесі")
    c1, c2, c3 = st.columns(3)
    c1.metric("Дұрыс жауап", f"{correct}/{total}")
    c2.metric("Нәтиже", f"{percent}%")
    c3.metric("Баға", "5" if percent >= 90 else "4" if percent >= 70 else "3" if percent >= 50 else "2")

    if percent >= 80:
        st.success("Жарайсыз! Тақырыпты жақсы меңгергенсіз.")
    elif percent >= 50:
        st.warning("Жақсы нәтиже. Қателерді қайталап, тақырыпты бекітіңіз.")
    else:
        st.error("Тақырыпты қайта қарап, қосымша жаттығу орындау ұсынылады.")

    st.subheader("Жауаптарды талдау")
    for i, q in enumerate(selected, 1):
        user_answer = answers.get(q["id"])
        if user_answer == q["answer"]:
            st.success(f"{i}. Дұрыс: {q['answer']}")
        else:
            st.error(f"{i}. Сіздің жауабыңыз: {user_answer or 'Жауап берілмеді'}")
            st.info(f"Дұрыс жауап: {q['answer']}")
        st.caption(q.get("explanation", ""))

    record = {
        "Күні": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Оқушы": student_name.strip() or "Аты көрсетілмеген",
        "Тақырып": topic,
        "Дұрыс жауап": correct,
        "Сұрақ саны": total,
        "Нәтиже (%)": percent
    }
    results = pd.DataFrame([record])
    if RESULTS_PATH.exists():
        old = pd.read_csv(RESULTS_PATH)
        results = pd.concat([old, results], ignore_index=True)
    results.to_csv(RESULTS_PATH, index=False, encoding="utf-8-sig")

    st.download_button(
        "⬇️ Нәтижені CSV форматында жүктеу",
        data=results.to_csv(index=False).encode("utf-8-sig"),
        file_name="test_nәtizhesi.csv",
        mime="text/csv"
    )

st.markdown("---")
st.caption("AI Test Generator | Оқу жобасы | Python + Streamlit + Scikit-learn")
