import streamlit as st
import random
import json
import time
import sqlite3
import pandas as pd

from streamlit_autorefresh import st_autorefresh

from evaluator import evaluate_answer
from confidence_score import calculate_confidence
from voice_input import get_voice_input
from feedback import give_feedback

st.set_page_config(page_title="Smart Interview Bot", page_icon="🎤")

st.title("🎤 Smart Interview Bot")

# ---------------------------
# Database setup
# ---------------------------
conn = sqlite3.connect("interview_history.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    score REAL
)
""")
conn.commit()

# ---------------------------
# Load questions
# ---------------------------
with open("questions.json") as f:
    data = json.load(f)

# ---------------------------
# Select category
# ---------------------------
category = st.selectbox(
    "Choose Interview Type",
    ["technical", "hr", "coding"]
)

# ---------------------------
# Session state initialization
# ---------------------------
if "questions_list" not in st.session_state:
    st.session_state["questions_list"] = []

if "current_index" not in st.session_state:
    st.session_state["current_index"] = 0

if "scores" not in st.session_state:
    st.session_state["scores"] = []

if "interview_started" not in st.session_state:
    st.session_state["interview_started"] = False

if "start_time" not in st.session_state:
    st.session_state["start_time"] = time.time()

# ---------------------------
# Start interview
# ---------------------------
if not st.session_state["interview_started"]:
    if st.button("Start Interview"):
        total_questions = min(5, len(data[category]))

        st.session_state["questions_list"] = random.sample(
            data[category], total_questions
        )

        st.session_state["current_index"] = 0
        st.session_state["scores"] = []
        st.session_state["interview_started"] = True
        st.session_state["start_time"] = time.time()

        st.rerun()

# ---------------------------
# Interview flow
# ---------------------------
if st.session_state["interview_started"]:
    # Auto refresh every 1 sec
    st_autorefresh(interval=1000, key="timer_refresh")

    index = st.session_state["current_index"]

    if index < len(st.session_state["questions_list"]):
        question = st.session_state["questions_list"][index]

        # Live timer
        elapsed = int(time.time() - st.session_state["start_time"])
        remaining = max(0, 60 - elapsed)

        st.write(f"⏱ Time Remaining: {remaining} sec")

        if remaining <= 0:
            st.warning("⏰ Time up! Moving to next question.")
            st.session_state["scores"].append(0)
            st.session_state["current_index"] += 1
            st.session_state["start_time"] = time.time()
            st.rerun()

        st.write(f"## Question {index + 1}")
        st.write(question)

        answer = st.text_area(
            "Your Answer",
            key=f"answer_{index}"
        )

        # Voice input
        if st.button("🎙 Speak Answer", key=f"voice_{index}"):
            voice_text = get_voice_input()
            st.write("You said:", voice_text)
            answer = voice_text

        # Next question
        if st.button("Submit & Next", key=f"next_{index}"):
            score = evaluate_answer(question, answer)
            confidence = calculate_confidence(answer)
            feedback = give_feedback(score)

            st.write(f"### AI Score: {score}/10")
            st.write(f"### Confidence: {confidence}%")
            st.write("### Feedback:")
            st.write(feedback)

            st.session_state["scores"].append(score)
            st.session_state["current_index"] += 1
            st.session_state["start_time"] = time.time()

            st.rerun()

    else:
        avg_score = sum(st.session_state["scores"]) / len(
            st.session_state["scores"]
        )

        # Save history
        cursor.execute(
            "INSERT INTO history (category, score) VALUES (?, ?)",
            (category, avg_score)
        )
        conn.commit()

        st.success(
            f"🎉 Interview Completed! Average Score: {avg_score:.1f}/10"
        )

        # Previous scores chart
        st.write("## 📊 Previous Interview Scores")

        history_df = pd.read_sql_query(
            "SELECT * FROM history",
            conn
        )

        if not history_df.empty:
            st.line_chart(history_df["score"])

        # Restart interview
        if st.button("Start New Interview"):
            st.session_state["interview_started"] = False
            st.session_state["questions_list"] = []
            st.session_state["current_index"] = 0
            st.session_state["scores"] = []
            st.session_state["start_time"] = time.time()

            st.rerun()