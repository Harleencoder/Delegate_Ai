import streamlit as st
from pathlib import Path
import base64


# ==================================================
# MARINE INTELLIGENCE ICON
# ==================================================

def intelligence_icon():

    svg = """
    <svg xmlns="http://www.w3.org/2000/svg"
         width="24" height="24"
         viewBox="0 0 24 24"
         fill="none"
         stroke="#14B8A6"
         stroke-width="1.7"
         stroke-linecap="round"
         stroke-linejoin="round">

        <path d="M12 2L14.5 9.5L22 12
                 L14.5 14.5L12 22
                 L9.5 14.5L2 12
                 L9.5 9.5Z"/>

    </svg>
    """

    encoded = base64.b64encode(
        svg.encode("utf-8")
    ).decode("utf-8")

    return (
        f'<img src="data:image/svg+xml;base64,{encoded}" '
        f'width="22" height="22" alt="" />'
    )


# ==================================================
# MARINE SIDEBAR
# ==================================================

def show_sidebar(pages):

    logo_path = (
        Path(__file__).parent / "assets" / "logo.svg"
    )

    logo_base64 = base64.b64encode(
        logo_path.read_bytes()
    ).decode("utf-8")

    with st.sidebar:

        # Marine Branding

        st.html(f"""
<div class="brand-container">

    <img
        src="data:image/svg+xml;base64,{logo_base64}"
        class="marine-logo"
        alt="Marine Logo"
    />

    <div>
        <div class="brand-name">Marine</div>
        <div class="brand-tagline">
            Intelligent Workspace
        </div>
    </div>

</div>
""")

        st.divider()

        # Workspace Navigation

        st.html("""
<div class="sidebar-label">
    WORKSPACE
</div>
""")

        st.page_link(
            pages["overview"],
            label="Overview",
            icon=":material/dashboard:"
        )

        st.page_link(
            pages["tasks"],
            label="Delegate Tasks",
            icon=":material/task_alt:"
        )

        st.page_link(
            pages["calls"],
            label="AI Calls",
            icon=":material/call:"
        )

        st.page_link(
            pages["contacts"],
            label="Contacts",
            icon=":material/group:"
        )

        st.page_link(
            pages["assistant"],
            label="AI Assistant",
            icon=":material/auto_awesome:"
        )

        st.divider()

        # Marine Intelligence Card

        st.html(f"""
<div class="intelligence-card">

    <div class="intelligence-icon">
        {intelligence_icon()}
    </div>

    <div class="intelligence-title">
        Marine Intelligence
    </div>

    <div class="intelligence-subtitle">
        Powered by Gemini AI
    </div>

    <div class="intelligence-divider"></div>

    <div class="intelligence-description">
        Delegate. Automate. Achieve.
    </div>

</div>

<div class="marine-copyright">
    MARINE © 2026 · V1.0
</div>
""")