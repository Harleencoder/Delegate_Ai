
import streamlit as st

from pathlib import Path
from sidebar import show_sidebar

from pages.save_tasks import page_tasks
from pages.execute_calls import page_calls
from pages.dashboard import page_dashboard
from pages.save_contacts import page_contacts
from pages.ai_dashboard import page_ai_dashboard


# ==================================================
# MARINE — APPLICATION CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).parent

st.set_page_config(
    page_title="Marine",
    page_icon=str(BASE_DIR / "assets" / "logo.svg"),
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# LOAD GLOBAL STYLING
# ==================================================

def load_css():

    css_file = BASE_DIR / "assets" / "style.css"

    css = css_file.read_text(encoding="utf-8")

    st.html(f"<style>{css}</style>")


# ==================================================
# MAIN APPLICATION
# ==================================================

def main():

    load_css()

    pages = {

        "overview": st.Page(
            page_dashboard,
            title="Overview",
            icon=":material/dashboard:",
            default=True
        ),

        "tasks": st.Page(
            page_tasks,
            title="Delegate Tasks",
            icon=":material/task_alt:",
            url_path="tasks"
        ),

        "calls": st.Page(
            page_calls,
            title="AI Calls",
            icon=":material/call:",
            url_path="calls"
        ),

        "contacts": st.Page(
            page_contacts,
            title="Contacts",
            icon=":material/group:",
            url_path="contacts"
        ),

        "assistant": st.Page(
            page_ai_dashboard,
            title="AI Assistant",
            icon=":material/auto_awesome:",
            url_path="assistant"
        )
    }

    # Register application navigation

    pg = st.navigation(
        list(pages.values()),
        position="hidden"
    )

    # Share page objects with dashboard shortcuts

    st.session_state["marine_pages"] = pages

    # Display custom sidebar

    show_sidebar(pages)

    # Run selected page

    pg.run()


if __name__ == "__main__":
    main()
