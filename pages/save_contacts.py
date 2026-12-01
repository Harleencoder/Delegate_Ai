import streamlit as st
from html import escape
from datetime import datetime, timedelta

from aiagent_contacts import (
    agentic_contacts,
    list_contact,
    search_contact,
    save_contact,
    get_phone
)

from database import (
    contacts_collection,
    tasks_collection
)


# =========================================
# STATISTICS CARD
# =========================================

def contact_stat(label, value, icon, color):

    st.html(f"""
        <div class="marine-compact-stat">
            <div class="compact-stat-heading">
                <span style="color:{color};">
                    {icon}
                </span>
                {label}
            </div>
            <div class="compact-stat-value">
                {value}
            </div>
        </div>
    """)


# =========================================
# CONTACT CARD
# =========================================

def display_contact(contact, task_counts):

    name = contact.get("name", "Unknown").title()

    phone = get_phone(contact)

    initials = "".join(
        word[0] for word in name.split()[:2]
    ).upper()

    assigned_tasks = task_counts.get(
        contact.get("name", "").lower(), 0
    )

    email = contact.get("email", "")

    email_html = ""

    if email:
        email_html = f"""
            <div class="marine-contact-detail">
                {escape(str(email))}
            </div>
        """

    st.html(f"""
        <div class="marine-contact-card">

            <div class="marine-contact-header">

                <div class="marine-contact-avatar">
                    {escape(initials)}
                </div>

                <div class="marine-contact-identity">

                    <div class="marine-contact-name">
                        {escape(name)}
                    </div>

                    <div class="marine-contact-detail">
                        {escape(str(phone))}
                    </div>

                    {email_html}

                </div>

            </div>

            <div class="marine-contact-footer">

                <span>Assigned Tasks</span>

                <strong>{assigned_tasks}</strong>

            </div>

        </div>
    """)


# =========================================
# AI CONTACT ASSISTANT
# =========================================

def process_contact_request(prompt, direct_result=None):

    st.session_state.marine_contact_messages.append({
        "role": "user",
        "content": prompt
    })

    try:

        if direct_result is not None:

            result = direct_result

        else:

            with st.spinner(
                "Marine is processing your request..."
            ):

                result = agentic_contacts(
                    input_list=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

    except Exception as error:

        print("CONTACT AGENT ERROR:", error)

        result = (
            "Unable to complete your request. "
            "Please check the Contact Directory "
            "before retrying."
        )

    st.session_state.marine_contact_messages.append({
        "role": "assistant",
        "content": str(result)
    })

    st.rerun()


# =========================================
# MAIN CONTACTS PAGE
# =========================================

def page_contacts():

    if "marine_contact_messages" not in st.session_state:

        st.session_state.marine_contact_messages = []

    contacts = list(
        contacts_collection.find().sort("name", 1)
    )

    tasks = list(
        tasks_collection.find(
            {},
            {"name": 1}
        )
    )

    task_counts = {}

    for task in tasks:

        name = str(
            task.get("name", "")
        ).lower().strip()

        task_counts[name] = (
            task_counts.get(name, 0) + 1
        )

    assigned_contacts = sum(
        1 for contact in contacts
        if task_counts.get(
            contact.get("name", "").lower(), 0
        ) > 0
    )

    recent_contacts = 0

    cutoff = datetime.now() - timedelta(days=7)

    for contact in contacts:

        created_at = contact.get("created_at")

        if isinstance(created_at, datetime):

            comparison_cutoff = cutoff

            if created_at.tzinfo is not None:
                comparison_cutoff = datetime.now(
                    created_at.tzinfo
                ) - timedelta(days=7)

            if created_at >= comparison_cutoff:
                recent_contacts += 1

    # =====================================
    # PAGE HEADER
    # =====================================

    st.title("Contacts")

    st.caption(
        "Manage your network and simplify communication."
    )

    # =====================================
    # HERO SECTION
    # =====================================

    st.html("""
        <div class="marine-hero marine-contacts-hero">

            <div class="marine-contacts-hero-content">

                <div class="marine-eyebrow">
                    MARINE CONTACT INTELLIGENCE
                </div>

                <div class="marine-hero-title">
                    Connections that matter.
                </div>

                <p class="marine-contacts-description">
                    Build your network, organize your
                    contacts, and make every delegation
                    effortless.
                </p>

            </div>

            <div class="marine-network-visual">

                <div class="marine-network-orbit"></div>

                <div class="marine-network-center">
                    M
                </div>

                <div class="marine-network-node node-one">
                    <span></span>
                </div>

                <div class="marine-network-node node-two">
                    <span></span>
                </div>

                <div class="marine-network-node node-three">
                    <span></span>
                </div>

                <div class="marine-network-node node-four">
                    <span></span>
                </div>

            </div>

        </div>
    """)

    st.write("")

    # =====================================
    # STATISTICS
    # =====================================

    c1, c2, c3 = st.columns(3)

    with c1:

        contact_stat(
            "Total Contacts",
            len(contacts),
            "◉",
            "#0891B2"
        )

    with c2:

        contact_stat(
            "Assigned Contacts",
            assigned_contacts,
            "✓",
            "#10B981"
        )

    with c3:

        contact_stat(
            "Recent Contacts",
            recent_contacts,
            "+",
            "#0D9488"
        )

    st.write("")

    # =====================================
    # PAGE TABS
    # =====================================

    assistant_tab, directory_tab, add_tab = st.tabs([
        "AI Contact Assistant",
        "Contact Directory",
        "Add Contact"
    ])

    # =====================================
    # AI CONTACT ASSISTANT
    # =====================================

    with assistant_tab:

        st.subheader("Manage contacts with AI")

        st.caption(
            "Add, find, update and organize your "
            "contacts using natural language."
        )

        with st.container(border=True):

            st.markdown("**Quick Actions**")

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Show All Contacts",
                    icon=":material/group:",
                    use_container_width=True
                ):

                    process_contact_request(
                        "Show all contacts",
                        direct_result=list_contact()
                    )

                if st.button(
                    "Find a Contact",
                    icon=":material/search:",
                    use_container_width=True
                ):

                    st.info(
                        "Try: Find contact named Harleen"
                    )

            with col2:

                if st.button(
                    "Add a Contact",
                    icon=":material/person_add:",
                    use_container_width=True
                ):

                    st.info(
                        "Try: Save a contact named "
                        "Alex with phone number..."
                    )

                if st.button(
                    "Update Contact",
                    icon=":material/edit:",
                    use_container_width=True
                ):

                    st.info(
                        "Try: Update Alex's phone "
                        "number to..."
                    )

        st.write("")

        left, right = st.columns([4, 1])

        with left:

            st.markdown("**Conversation**")

        with right:

            if st.button(
                "Clear Chat",
                icon=":material/delete:",
                use_container_width=True
            ):

                st.session_state.marine_contact_messages = []

                st.rerun()

        if not st.session_state.marine_contact_messages:

            with st.chat_message(
                "assistant",
                avatar=":material/auto_awesome:"
            ):

                st.markdown(
                    "Hello! I'm your Marine Contact Assistant. "
                    "I can help you save, search, update "
                    "and manage your contacts."
                )

        for message in (
            st.session_state.marine_contact_messages
        ):

            avatar = (
                ":material/auto_awesome:"
                if message["role"] == "assistant"
                else ":material/person:"
            )

            with st.chat_message(
                message["role"],
                avatar=avatar
            ):

                st.markdown(message["content"])

        user_input = st.chat_input(
            "Ask Marine to manage your contacts...",
            key="marine_contact_chat"
        )

        if user_input:

            process_contact_request(user_input)

    # =====================================
    # CONTACT DIRECTORY
    # =====================================

    with directory_tab:

        st.subheader("Contact Directory")

        st.caption(
            "Browse and manage your saved network."
        )

        search = st.text_input(
            "Search contacts",
            placeholder="Search by name or phone...",
            label_visibility="collapsed",
            key="marine_contact_search"
        )

        sort_option = st.selectbox(
            "Sort contacts",
            [
                "Name: A to Z",
                "Name: Z to A",
                "Most Assigned Tasks"
            ]
        )

        filtered_contacts = contacts.copy()

        if search:

            query = search.lower().strip()

            filtered_contacts = [
                contact for contact in filtered_contacts
                if query in str(
                    contact.get("name", "")
                ).lower()
                or query in str(
                    get_phone(contact)
                ).lower()
                or query in str(
                    contact.get("email", "")
                ).lower()
            ]

        if sort_option == "Name: Z to A":

            filtered_contacts.sort(
                key=lambda c: c.get("name", ""),
                reverse=True
            )

        elif sort_option == "Most Assigned Tasks":

            filtered_contacts.sort(
                key=lambda c: task_counts.get(
                    c.get("name", "").lower(), 0
                ),
                reverse=True
            )

        st.caption(
            f"{len(filtered_contacts)} contacts found"
        )

        if not filtered_contacts:

            st.info("No matching contacts found.")

        for index in range(
            0, len(filtered_contacts), 2
        ):

            columns = st.columns(2)

            for column, contact in zip(
                columns,
                filtered_contacts[index:index + 2]
            ):

                with column:

                    display_contact(
                        contact,
                        task_counts
                    )

    # =====================================
    # MANUAL ADD CONTACT
    # =====================================

    with add_tab:

        st.subheader("Add a New Contact")

        st.caption(
            "Save contact details directly without "
            "using the AI assistant."
        )

        with st.container(border=True):

            with st.form(
                "marine_add_contact",
                clear_on_submit=False
            ):

                name = st.text_input(
                    "Full Name",
                    placeholder="Enter contact name"
                )

                phone = st.text_input(
                    "Phone Number",
                    placeholder="+91XXXXXXXXXX"
                )

                submitted = st.form_submit_button(
                    "Save Contact",
                    type="primary",
                    icon=":material/person_add:",
                    use_container_width=True
                )

                if submitted:

                    if not name.strip() or not phone.strip():

                        st.warning(
                            "Please enter both name "
                            "and phone number."
                        )

                    else:

                        try:

                            result = save_contact({
                                "name": name,
                                "phone": phone
                            })

                            if "Contact Saved Successfully" in result:

                                st.session_state[
                                    "marine_contact_notice"
                                ] = result

                                st.rerun()

                            else:

                                st.warning(result)

                        except Exception as error:

                            print("SAVE CONTACT ERROR:", error)

                            st.error(
                                "Unable to save contact. "
                                "Check the directory before retrying."
                            )

            if "marine_contact_notice" in st.session_state:

                st.success(
                    st.session_state.pop(
                        "marine_contact_notice"
                    )
                )