import streamlit as st
import pandas as pd
import re
import base64
import os
import io
import unicodedata
import json
import urllib.request
from datetime import date, datetime
from pathlib import Path
# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CO-PO Management Internal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)    
# ==================================================
# 2. SESSION STATE INITIALIZATION
# ==================================================

defaults = {
    "logged_in": False,
    "user_role": None,
    "user_name": None,
    "user_email": None,
    "teacher_courses": None,
    "selected_course_details": None,
    "open_data_entry": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value
# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def normalize_email(value):
    """Remove surrounding spaces and convert an email to lowercase."""
    return str(value).strip().lower()

def logout_user():

    # Clear application login information

    st.session_state["logged_in"] = False
    st.session_state["user_role"] = None
    st.session_state["user_name"] = None
    st.session_state["user_email"] = None
    st.session_state["teacher_courses"] = None
    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False

    # Clear all teacher dropdown selections

    for key in list(st.session_state.keys()):

        if key.startswith("teacher_"):
            del st.session_state[key]

    # End Google authentication
    # Streamlit handles the logout rerun.

    st.logout()

# ==================================================
# 4. GOOGLE AUTHENTICATION
# ==================================================

if not st.user.get("is_logged_in", False):

    # Clear previous application session
    st.session_state["logged_in"] = False
    st.session_state["user_role"] = None
    st.session_state["user_name"] = None
    st.session_state["user_email"] = None
    st.session_state["teacher_courses"] = None
    st.session_state["selected_course_details"] = None
    st.session_state["open_data_entry"] = False

    # Clear previous teacher dropdown selections
    for key in list(st.session_state.keys()):
        if key.startswith("teacher_"):
            del st.session_state[key]

    # Show the designed front page only before Google login
    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #20243A,
            #343B50,
            #20243A
        );
    }

    .block-container {
        padding-top: 0rem;
        padding-bottom: 0rem;
    }

    /* Main animation container */

    .intro-container {
        height: 82vh;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
    }

    /* Application name */

    .app-name {
        color: #E8D7B5;
        font-size: 45px;
        font-weight: 900;
        letter-spacing: 2px;
        text-transform: uppercase;
        text-shadow: 0px 4px 15px rgba(0,0,0,0.25);
        animation: titleAnimation 2s ease-in-out forwards;
    }

    /* Developer information */

    .developer-info {
        margin-top: 28px;
        text-align: center;
        opacity: 0;
        animation: developerAnimation 1.5s ease forwards;
        animation-delay: 1.8s;
    }

    .developer-name {
        color: #B99A62;
        font-size: 23px;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin-bottom: 10px;
    }

    .department {
        color: #E8D7B5;
        font-size: 17px;
        font-weight: 500;
        letter-spacing: 1px;
        line-height: 1.9;
    }

    .college {
        color: #E8D7B5;
        font-size: 16px;
        font-weight: 400;
        letter-spacing: 0.5px;
    }

    /* College logo */

    .college-logo {
        width: 250px;
        height: auto;
        margin-top: 18px;
        object-fit: contain;
    }

    /* Animations */

    @keyframes titleMoveUp {

        0% {
            transform: translateY(100px);
            opacity: 0;
        }

        100% {
            transform: translateY(-180px);
            opacity: 1;
        }

    }

    @keyframes titleAnimation {

        0% {
            transform: translateY(100px) scale(0.8);
            opacity: 0;
        }

        50% {
            opacity: 1;
        }

        100% {
            transform: translateY(-20px) scale(1);
            opacity: 1;
        }

    }

    @keyframes developerAnimation {

        from {
            opacity: 0;
            transform: translateY(35px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }

    }

    /* Button styling */

    div.stButton > button {
        background-color: #E8D7B5;
        color: #20243A;
        border-radius: 30px;
        border: none;
        min-height: 48px;
        font-size: 16px;
        font-weight: 700;
    }

    div.stButton > button:hover {
        background-color: white;
        color: #20243A;
        border: none;
    }
    
    </style>
    """, unsafe_allow_html=True)


# ==================================================
# LOGIN PAGE DESIGN
# ==================================================

    st.markdown("""
    <style>

    /* Keep the description below the Login control */
    .login-container {
        margin-top: 8px;
        text-align: center;
        color: #FFFFFF;
        width: 100%;
        opacity: 0;
        animation: loginAnimation 1s ease forwards;
        animation-delay: 3.3s;
    }

    .login-container p {
        color: #F7F5EF;
        font-size: 16px;
        line-height: 1.6;
        text-align: center;
        margin-top: 0;
    }

    /* Style only the Login button, not dashboard buttons */
    div.st-key-login_button {
        display: flex;
        flex-direction: column;
        align-items: center;
        width: 100% !important;
        visibility: hidden;
        opacity: 0;
        animation: loginAnimation 1s ease forwards;
        animation-delay: 3.3s;
    }

    div.st-key-login_button div.stButton {
        display: flex;
        justify-content: center;
        width: 100% !important;
    }

    div.st-key-login_button button {
        width: auto !important;
        min-height: 64px !important;
        margin: 0 auto !important;
        padding: 0.1rem 1rem !important;
        background: transparent !important;
        color: #E8D7B5 !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Streamlit puts the button label inside a paragraph */
    div.st-key-login_button button p {
        font-size: 44px !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
    }

    /* Show Login and description after the texts above */
    @keyframes loginAnimation {
        from {
            visibility: visible;
            opacity: 0;
            transform: translateY(35px);
        }

        to {
            visibility: visible;
            opacity: 1;
            transform: translateY(0);
        }
    }

    div.st-key-login_button button:hover {
        background: transparent !important;
        color: #FFFFFF !important;
        border: none !important;
        box-shadow: none !important;
    }

    div.st-key-login_button button:focus {
        outline: none !important;
        box-shadow: none !important;
    }

    </style>
    """, unsafe_allow_html=True)

    logo_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Logo1.webp.png"
    )

    with open(logo_path, "rb") as logo_file:
        logo_base64 = base64.b64encode(logo_file.read()).decode()

    st.html(f"""
    <div class="intro-container">
        <div class="app-name">
            MIMAMSA PACE
        </div>

        <div class="developer-info">
            <div class="developer-name">
                Processing and Assessment for Continuous Evaluation
            </div>

            <div class="department">
                Department of Statistics
            </div>

            <div class="college">
                B.C.M. College, Kottayam (Autonomous)
            </div>

            <img
                src="data:image/png;base64,{logo_base64}"
                class="college-logo"
            />
        </div>
    </div>
    """)

    # Keep Login in the horizontal centre of the page.
    left_space, login_column, right_space = st.columns([1, 2, 1])

    with login_column:
        login_clicked = st.button("Login", key="login_button", use_container_width=True)

    if login_clicked:
        st.login()

    # This description remains directly below the Login heading.
    st.markdown("""
    <div class="login-container">
        <p>
            Sign in using your institutional Google account
            to access the academic management portal.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.stop()
# ==================================================
# 10. VERIFY GOOGLE ACCOUNT
# ==================================================

email = normalize_email(
    st.user.get("email", "")
)

email_verified = st.user.get(
    "email_verified", False
)


if (
    not email
    or email_verified is not True
    or not email.endswith("@bcmcollege.ac.in")
):

    st.session_state["logged_in"] = False

    st.error(
        "Access denied. Please sign in using your verified "
        "BCM College institutional Google account."
    )

    if st.button("Sign out"):
        logout_user()

    st.stop()
    
# ==================================================
# GLOBAL LOGOUT BUTTON
# ==================================================

header_col, logout_col = st.columns([8, 1])

with logout_col:

    if st.button(
        "Logout",
        key="top_logout",
        use_container_width=True
    ):

        logout_user()


