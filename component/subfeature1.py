import streamlit as st
import time
import base64
from llm.textgenerator import generate_possible_text

def get_question():
    response = generate_possible_text()
    risk = response["risk"]
    generated_text = response["generated_text"]
    explanation = response["explanation"]
    return risk, generated_text, explanation

def initialize_session_state():
    if 'quiz_data' not in st.session_state:
        st.session_state.quiz_data = None
    if 'form_count' not in st.session_state:
        st.session_state.form_count = 0
    if 'start_quiz' not in st.session_state:
        st.session_state.start_quiz = False

def is_correct_ans(user_choice, correct_answer):
    return user_choice.lower() in correct_answer.lower()

def sub_feature():
    st.title('🎓 Education Quiz')
    st.markdown("Test your scam-spotting skills! Can you identify the risk in these real-world scenarios?")
    st.markdown("---")

    initialize_session_state()

    if not st.session_state.start_quiz:
        # Center the image and button using a single container with custom CSS
        st.markdown(
            """
            <style>
            .center-container {
                display: flex;
                flex-direction: column;
                align-items: center;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
        
        with st.container():
            st.markdown('<div class="center-container">', unsafe_allow_html=True)
            st.image("education.png")
            if st.button("🚀 Start Quiz", type="primary"):
                st.session_state.start_quiz = True
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    else:
        # --- Quiz Interface ---
        if st.session_state.quiz_data is None:
            with st.spinner("Generating your first question..."):
                st.session_state.quiz_data = get_question()

        col1, col2 = st.columns([3, 1])
        with col2:
            if st.button("🔄 New Question", use_container_width=True):
                with st.spinner("Fetching a new scenario..."):
                    st.session_state.quiz_data = get_question()
                    st.session_state.form_count += 1
                    st.rerun()

        quiz_data = st.session_state.quiz_data
        ans, qn, explanation = quiz_data

        with st.container(border=True):
            st.markdown("#### Scenario:")
            indented_qn = qn.replace('\\n', '\\n> ')
            st.markdown(f"> {indented_qn}")
            st.markdown("---")

            form = st.form(key=f"quiz_form_{st.session_state.form_count}")
            user_choice = form.radio(
                "**Based on the scenario, what is the risk level?**",
                ("High", "Moderate", "Low"),
                horizontal=True
            )
            submitted = form.form_submit_button("✅ Submit Answer")
            
            if submitted:
                if is_correct_ans(user_choice, ans):
                    st.success("Correct! Well done.")
                    st.balloons()
                else:
                    st.error(f"Incorrect. The correct answer is: **{ans.capitalize()}**")
                
                with st.expander("**View Detailed Explanation**", expanded=True):
                    st.info(explanation)
