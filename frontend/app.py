# frontend/app.py
#
# Run with:
#   streamlit run frontend/app.py
# (from inside the auth_app/ directory)

import sys
import os

# -------------------------------------------------------------------
# Make sure "auth_app/" is on the path, so that imports like
# `from frontend.pages import login` resolve correctly no matter
# where this script is launched from.
# -------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from frontend.pages import login, create_account


# -------------------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------------------
# Must be the FIRST Streamlit command in the script.
st.set_page_config(
    page_title="Auth App",
    page_icon="🔐",
    layout="centered",
)


# -------------------------------------------------------------------
# PAGE REGISTRY
# -------------------------------------------------------------------
# Maps a page NAME (shown in the sidebar) to the FUNCTION that
# renders it. Adding a new page later = one new entry here.
# -------------------------------------------------------------------
PAGES = {
    "Log In": login.render,
    "Create Account": create_account.render,
}


# -------------------------------------------------------------------
# SESSION STATE — REMEMBER WHICH PAGE WE'RE ON
# -------------------------------------------------------------------
# st.session_state persists across reruns (every click reruns the
# whole script in Streamlit). Without this, the app would always
# reset to the first page after every interaction.
#
# This is also what login.py and create_account.py write to when
# their "Go to ..." buttons are clicked (Steps 9 & 10).
# -------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state["page"] = "Log In"   # default page on first load


# -------------------------------------------------------------------
# SIDEBAR NAVIGATION
# -------------------------------------------------------------------
with st.sidebar:
    st.title("🔐 Auth App")
    st.write("---")

    choice = st.radio(
        "Navigate to",
        list(PAGES.keys()),
        index=list(PAGES.keys()).index(st.session_state["page"]),
        key="nav_radio",
    )
    st.session_state["page"] = choice

    st.write("---")
    st.caption("Powered by FastAPI + SQLite")


# -------------------------------------------------------------------
# RENDER THE SELECTED PAGE
# -------------------------------------------------------------------
# Looks up the current page name in PAGES, calls its render() function.
PAGES[st.session_state["page"]]()