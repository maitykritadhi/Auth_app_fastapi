# frontend/pages/create_account.py

import streamlit as st
from frontend.api_client import register


# -------------------------------------------------------------------
# WHY A render() FUNCTION INSTEAD OF TOP-LEVEL CODE?
# -------------------------------------------------------------------
# app.py (Step 11) will import this file and call create_account.render()
# only when the user picks "Create Account" in the sidebar.
#
# If we wrote this code at the top level instead of inside a function,
# it would run automatically on import — even if the user is on the
# Login page. Wrapping it in render() means it only executes when
# we explicitly call it.
# -------------------------------------------------------------------

def render() -> None:
    st.title("🆕 Create Account")
    st.write("Fill in the details below to get started.")

    # -----------------------------------------------------------------
    # st.form() groups inputs together so the page doesn't rerun on
    # every keystroke — it only submits when the button is clicked.
    # This is a Streamlit-specific pattern, very important for forms.
    # -----------------------------------------------------------------
    with st.form("register_form", clear_on_submit=False):
        username = st.text_input("Username", placeholder="choose_a_username")
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input(
            "Password",
            type="password",
            placeholder="At least 6 characters",
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Repeat your password",
        )
        submitted = st.form_submit_button("Create Account", use_container_width=True)

    # -----------------------------------------------------------------
    # Everything below only runs AFTER the button is clicked.
    # Before that, `submitted` is False and we skip all of this.
    # -----------------------------------------------------------------
    if submitted:

        # --- CLIENT-SIDE VALIDATION (before even calling the API) -------
        # Catches obvious mistakes fast, without a network round-trip.

        if not all([username, email, password, confirm_password]):
            st.warning("Please fill in all fields.")
            return

        if password != confirm_password:
            st.error("Passwords do not match.")
            return

        if len(password) < 6:
            st.error("Password must be at least 6 characters.")
            return

        # --- CALL THE BACKEND --------------------------------------------
        # st.spinner shows a loading indicator while the request is in flight.

        with st.spinner("Creating your account…"):
            result = register(username.strip(), email.strip(), password)

        # --- HANDLE THE RESULT --------------------------------------------

        if result.ok:
            st.success(
                f"✅ Account created for **{result.data['username']}**! "
                "Head over to **Log In** to access your account."
            )
            # Give the user a one-click way to jump to the login page
            if st.button("➡️ Go to Log In"):
                st.session_state["page"] = "Log In"
                st.rerun()

        elif result.status_code == 409:
            # 409 Conflict → username or email already taken
            st.error(f"⚠️ {result.error}")

        else:
            # Anything else (backend down, unexpected error, etc.)
            st.error(f"Something went wrong: {result.error}")

    st.divider()
    st.caption("Already have an account? Use the sidebar to navigate to **Log In**.")