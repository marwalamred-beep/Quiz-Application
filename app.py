import streamlit as st
from quiz_manager import load_questions, grade_answers, QuizDataError

st.set_page_config(page_title="QuizUp", page_icon="🧠", layout="centered")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.stApp{background:#F0F7FF;color:#1E293B;font-family:Inter,sans-serif}
.block-container{max-width:850px;padding-top:2rem}
.hero{background:linear-gradient(125deg,#2563EB,#1E40AF);color:white;padding:1.6rem;border-radius:22px;margin-bottom:1.2rem}
.hero h1{color:white;margin:0;font-size:2rem}.hero p{color:#DBEAFE;margin:.4rem 0 0}
.panel{background:white;border:1px solid #DBEAFE;border-radius:17px;padding:1.1rem 1.2rem;margin:.7rem 0;box-shadow:0 4px 16px #1e40af0b}
.stButton button{border-radius:12px;font-weight:650}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🧠 QuizUp</h1><p>Challenge yourself, learn something new, and track your score.</p></div>', unsafe_allow_html=True)

try:
    questions = load_questions()
except QuizDataError as exc:
    st.error(str(exc))
    st.stop()

if "started" not in st.session_state: st.session_state.started = False
if "submitted" not in st.session_state: st.session_state.submitted = False
if not st.session_state.started:
    st.markdown('<div class="panel"><h3>Welcome to QuizUp!</h3><p>Choose one answer for each question. Every correct answer earns one point.</p></div>', unsafe_allow_html=True)
    st.metric("Questions", len(questions))
    if st.button("🚀 Start quiz", type="primary", use_container_width=True):
        st.session_state.started = True
        st.rerun()
elif not st.session_state.submitted:
    st.progress(0)
    with st.form("quiz"):
        answers = {}
        for i, q in enumerate(questions, 1):
            st.markdown(f'<div class="panel"><b style="color:#2563EB">QUESTION {i}/{len(questions)}</b><h4>{q["question"]}</h4></div>', unsafe_allow_html=True)
            opts = {o["value"]: o["text"] for o in q["options"]}
            answers[q["id"]] = st.radio("Select an answer", list(opts), format_func=lambda x, d=opts: d[x], key=f"q_{q['id']}", index=None)
        submit = st.form_submit_button("Submit answers", type="primary", use_container_width=True)
    if submit:
        missing = sum(v is None for v in answers.values())
        if missing:
            st.warning(f"Please answer all questions. {missing} remaining.")
        else:
            st.session_state.answers = answers
            st.session_state.submitted = True
            st.rerun()
else:
    result = grade_answers(questions, st.session_state.answers)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("Your results")
    st.markdown(f'<h1 style="text-align:center;color:#2563EB;font-size:3rem">{result["score"]} / {result["total"]}</h1>', unsafe_allow_html=True)
    st.caption(f'{result["percentage"]:.0f}% correct')
    st.progress(result["percentage"] / 100)
    if result["percentage"] == 100: st.success("Perfect score! Excellent work 🎉")
    elif result["percentage"] >= 60: st.success("Great effort! Keep learning 🌟")
    else: st.info("Keep practicing. You can improve!")
    st.markdown('</div>', unsafe_allow_html=True)
    st.subheader("Answer review")
    for i, item in enumerate(result["details"], 1):
        st.markdown(f'**{"✅" if item["correct"] else "❌"} {i}. {item["question"]}**')
        st.write("Your answer: " + item["selected_text"])
        if not item["correct"]: st.write("Correct answer: **" + item["correct_text"] + "**")
        st.caption(item["explanation"])
        st.divider()
    if st.button("🔄 Try again", type="primary", use_container_width=True):
        st.session_state.started = False
        st.session_state.submitted = False
        st.session_state.pop("answers", None)
        st.rerun()
st.markdown('<p style="text-align:center;color:#64748B">QuizUp · Learn, practice, improve.</p>', unsafe_allow_html=True)
