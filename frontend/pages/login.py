# frontend/pages/login.py

import streamlit as st
from frontend.api_client import login


# -------------------------------------------------------------------
# This is the page where everything you designed comes together:
#   - LookupError in service.py → 404 in main.py → "user not found" here
#   - ValueError in service.py  → 401 in main.py → "wrong password" here
#   - Success                   → 200 in main.py → "Congrats, you are in!"
# -------------------------------------------------------------------

def render() -> None:
    st.title("🔐 Log In")
    st.write("Welcome back! Enter your credentials below.")

    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username", placeholder="your_username")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        submitted = st.form_submit_button("Log In", use_container_width=True)

    if submitted:

        # --- CLIENT-SIDE VALIDATION ------------------------------------
        if not username or not password:
            st.warning("Please fill in both fields.")
            return

        # --- CALL THE BACKEND --------------------------------------------
        with st.spinner("Checking your credentials…"):
            result = login(username.strip(), password)

        # --- HANDLE THE RESULT --------------------------------------------

        if result.ok:
            # 200 OK — this is the exact message your backend sends:
            # {"message": "Congrats, you are in!"}
            st.success("🎉 Congrats, you are in!")
            st.balloons()

        elif result.status_code == 404:
            # User does not exist at all — nudge them to register.
            # This is the behaviour you specifically asked for at the start.
            st.error(f"😕 {result.error}")
            st.info(
                "Looks like you don't have an account yet. "
                "Head over to **Create Account** to sign up!"
            )
            if st.button("➡️ Go to Create Account"):
                st.session_state["page"] = "Create Account"
                st.rerun()

        elif result.status_code == 401:
            # User exists, but the password is wrong.
            # Deliberately NOT suggesting sign-up here — they already
            # have an account, they just mistyped their password.
            st.error("❌ Incorrect password. Please try again.")

        else:
            # Backend unreachable or some other unexpected failure.
            st.error(f"Something went wrong: {result.error}")

    st.divider()
    st.caption("Don't have an account? Use the sidebar to navigate to **Create Account**.")