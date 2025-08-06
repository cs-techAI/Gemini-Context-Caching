#app.py
import streamlit as st
import os
import json
import bcrypt
from core import (
    vectorize_pdf,
    load_vectors_and_query_with_cache,
    get_available_grades_and_subjects,
    cache_pdf_context_to_gemini
)

USERS_FILE = "users.json"
GRADE_BASE_PATH = "data/grades"

def load_users():
    return json.load(open(USERS_FILE)) if os.path.exists(USERS_FILE) else {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())

st.set_page_config(page_title="📘 Chapter-Aware Vector PDF QA with Gemini Cache", layout="wide")
if "user" not in st.session_state:
    st.session_state.user = None
if "mode" not in st.session_state:
    st.session_state.mode = "Login"
if "vector_loaded" not in st.session_state:
    st.session_state.vector_loaded = False
if "cache_name" not in st.session_state:
    st.session_state.cache_name = None

users = load_users()

if not st.session_state.user:
    col1, col2, col3 = st.columns([2, 4, 2])
    with col2:
        st.markdown("### 🔐 Login or Signup")
        if st.session_state.mode == "Login":
            username = st.text_input("User ID")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                # FIXED bug: use password, not username!
                if username in users and verify_password(password, users[username]["password"]):
                    st.session_state.user = username
                    st.success(f"Welcome, {users[username]['name']}!")
                    st.rerun()
                else:
                    st.error("Invalid credentials.")
            st.button("Go to Signup", on_click=lambda: st.session_state.update(mode="Signup"))
        else:
            name = st.text_input("Full Name")
            new_user = st.text_input("User ID")
            new_pass = st.text_input("Password", type="password")
            confirm_pass = st.text_input("Confirm Password", type="password")
            if st.button("Signup"):
                if not all([name, new_user, new_pass, confirm_pass]):
                    st.error("All fields required.")
                elif new_user in users:
                    st.error("User ID already exists.")
                elif new_pass != confirm_pass:
                    st.error("Passwords do not match.")
                else:
                    users[new_user] = {"name": name, "password": hash_password(new_pass)}
                    save_users(users)
                    st.success("✅ Signup successful.")
                    st.session_state.mode = "Login"
                    st.rerun()
            st.button("Go to Login", on_click=lambda: st.session_state.update(mode="Login"))
    st.stop()

username = st.session_state.user
display_name = users[username]["name"]
st.sidebar.title(f"👋 Welcome, {display_name}")
if st.sidebar.button("🚪 Logout"):
    st.session_state.user = None
    st.session_state.vector_loaded = False
    st.session_state.cache_name = None
    st.rerun()

st.title("📘 Ask Questions from PDF (Gemini Explicit Context Caching)")

grades_subjects = get_available_grades_and_subjects(GRADE_BASE_PATH)
if not grades_subjects:
    st.warning("⚠️ No PDFs found in 'data/grades/' folder.")
    st.stop()

grade = st.selectbox("Select Grade", list(grades_subjects.keys()))
subject = st.selectbox("Select Subject", grades_subjects[grade])
pdf_path = os.path.join(GRADE_BASE_PATH, grade, f"{subject}.pdf")

if st.button("🔍 Convert PDF to Vector & Cache"):
    if os.path.exists(pdf_path):
        vectorize_pdf(grade, subject, pdf_path)
        cache_name = cache_pdf_context_to_gemini(pdf_path)
        st.session_state.cache_name = cache_name
        st.session_state.vector_loaded = True
        st.toast("✅ PDF vectorized locally & cached in Gemini for questions!", icon="✅")
    else:
        st.error("❌ PDF not found.")

if st.session_state.vector_loaded and st.session_state.cache_name:
    question = st.text_input("Ask a question about this document:")
    if question:
        answer, input_tokens, output_tokens, _, _ = load_vectors_and_query_with_cache(
            st.session_state.cache_name, question
        )
        st.markdown("### 🧠 Answer")
        st.success(answer)
        col1, col2 = st.columns(2)
        col1.metric("📥 Input Tokens", input_tokens)
        col2.metric("📤 Output Tokens", output_tokens)
