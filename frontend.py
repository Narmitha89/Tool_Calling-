
import streamlit as st
import requests

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Tool Dashboard",
    page_icon="🤖",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# ---------------- SESSION STATE ----------------

if "page" not in st.session_state:
    st.session_state["page"] = "Dashboard"


# ---------------- NAVIGATION CALLBACKS ----------------

def open_db_calling():
    st.session_state["page"] = "DB Calling"


def back_to_dashboard():
    st.session_state["page"] = "Dashboard"


# ---------------- ERROR HANDLING ----------------

def show_error(e):

    st.error("Something went wrong!")

    if e.response is not None:
        st.code(e.response.text)
    else:
        st.write(str(e))


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🤖 AI Assistant")
    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Select Page",
        ["Dashboard", "Web Search", "DB Calling"],
        key="page"
    )

    st.divider()

    st.write("### About")

    st.caption(
        "AI Tool Calling Application "
        "using Streamlit, FastAPI and LangChain."
    )

    st.divider()

    st.caption("Version 1.0")


# ---------------- WEB SEARCH DIALOG ----------------

@st.dialog("🌐 Web Search")
def web_search_dialog():

    st.write("Enter your search query")

    with st.form("WebSearchDialogForm"):

        query = st.text_input(
            "Search Query",
            placeholder="What do you want to search?"
        )

        submit = st.form_submit_button("Search")

        if submit:

            if query.strip():

                try:

                    with st.spinner("Searching the web..."):

                        response = requests.post(
                            f"{API_URL}/websearch",
                            json={"query": query},
                            timeout=60
                        )

                        response.raise_for_status()

                        result = response.json()

                    st.success("Search completed!")

                    st.subheader("Your Answer")

                    st.markdown(result["answer"])

                except requests.RequestException as e:

                    show_error(e)

            else:

                st.warning("Please enter a query.")


# ---------------- MAIN DASHBOARD ----------------

if page == "Dashboard":

    st.title("🤖 AI Tool Calling Dashboard")

    st.write("Welcome! Select a tool to get started.")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🌐 Web Search")

        st.write("Search information from the internet.")

        if st.button("Open Web Search", use_container_width=True):

            web_search_dialog()

    with col2:

        st.subheader("🗄️ DB Calling")

        st.write("Retrieve information from the database.")

        st.button(
            "Open DB Calling",
            use_container_width=True,
            on_click=open_db_calling
        )


# ---------------- WEB SEARCH PAGE ----------------

elif page == "Web Search":

    st.title("🌐 Web Search")

    st.write("Search for information from the internet.")

    st.divider()

    with st.form("WebSearchPageForm"):

        query = st.text_input(
            "Enter your question",
            placeholder="Example: What is Generative AI?"
        )

        submit = st.form_submit_button("Search")

        if submit:

            if query.strip():

                try:

                    with st.spinner("Searching the web..."):

                        response = requests.post(
                            f"{API_URL}/websearch",
                            json={"query": query},
                            timeout=60
                        )

                        response.raise_for_status()

                        result = response.json()

                    st.success("Search completed!")

                    st.subheader("Your Answer")

                    st.markdown(result["answer"])

                except requests.RequestException as e:

                    show_error(e)

            else:

                st.warning("Please enter a question.")

    # Back to Dashboard button

    st.divider()

    st.button(
        "🏠 Back to Dashboard",
        use_container_width=True,
        on_click=back_to_dashboard
    )


# ---------------- DATABASE PAGE ----------------

elif page == "DB Calling":

    st.title("🗄️ Database Calling")

    st.write("Enter your query to retrieve database information.")

    st.divider()

    with st.form("DBQueryForm"):

        db_query = st.text_input(
            "Enter your query",
            placeholder="Example: Show all students"
        )

        submit = st.form_submit_button("Execute Query")

        if submit:

            if db_query.strip():

                try:

                    with st.spinner("Fetching database records..."):

                        response = requests.post(
                            f"{API_URL}/db-query",
                            json={"query": db_query},
                            timeout=60
                        )

                        response.raise_for_status()

                        result = response.json()

                    st.success("Database response received!")

                    st.subheader("Your Answer")

                    st.markdown(result["answer"])

                except requests.RequestException as e:

                    show_error(e)

            else:

                st.warning("Please enter a query.")

    # Back to Dashboard button

    st.divider()

    st.button(
        "🏠 Back to Dashboard",
        use_container_width=True,
        on_click=back_to_dashboard
    )
