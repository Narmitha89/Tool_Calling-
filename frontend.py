
import streamlit as st
import requests

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Tool Dashboard",
    page_icon="🤖",
    layout="wide"
)

API_URL = "https://ai-tool-calling-backend.onrender.com"


# ---------------- SESSION STATE ----------------

if "page" not in st.session_state:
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

    st.radio(
        "Select Page",
        ["Dashboard"],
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

@st.dialog("🌐 Web Search",width = "large")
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


# ---------------- DB CALLING DIALOG ----------------

@st.dialog("🗄️ Database Calling",width = "large")
def db_calling_dialog():

    st.subheader("🔍 Ask Your Database")

    st.write(
        "Enter your question and select the table "
        "from which you want to retrieve information."
    )

    # Fetch available tables

    tables = []

    try:

        schema_response = requests.get(
            f"{API_URL}/schema",
            timeout=30
        )

        schema_response.raise_for_status()

        tables = schema_response.json()["tables"]

    except requests.RequestException as e:

        show_error(e)

    # ---------------- DATABASE QUERY FORM ----------------

    if tables:

        table_names = [
            table["table_name"]
            for table in tables
        ]

        with st.form("DBCallingDialogForm"):

            db_query = st.text_input(
                "Enter your query",
                placeholder="Example: Show all trainer notes"
            )

            selected_table = st.selectbox(
                "Select Database Table",
                table_names
            )

            submit = st.form_submit_button(
                "Execute Query",
                use_container_width=True
            )

            if submit:

                if db_query.strip():

                    try:

                        with st.spinner(
                            f"Fetching records from {selected_table}..."
                        ):

                            response = requests.post(
                                f"{API_URL}/db-query",
                                json={
                                    "query": db_query,
                                    "table_name": selected_table
                                },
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

    else:

        st.warning("No database tables available.")

    st.divider()

    # ---------------- AVAILABLE TABLES ----------------

    st.subheader("📋 Available Supabase Tables")

    if tables:

        for table in tables:

            table_name = table["table_name"]
            columns = table["columns"]

            st.button(
                f"📁 {table_name}",
                key=f"table_{table_name}",
                help="Columns: " + ", ".join(columns),
                use_container_width=True
            )


# ---------------- MAIN DASHBOARD ----------------

st.title("🤖 AI Tool Calling Dashboard")

st.write("Welcome! Select a tool to get started.")

st.divider()

col1, col2 = st.columns(2)


# ---------------- WEB SEARCH CARD ----------------

with col1:

    st.subheader("🌐 Web Search")

    st.write("Search information from the internet.")

    if st.button(
        "Open Web Search",
        use_container_width=True
    ):

        web_search_dialog()


# ---------------- DB CALLING CARD ----------------

with col2:

    st.subheader("🗄️ DB Calling")

    st.write("Retrieve information from the database.")

    if st.button(
        "Open DB Calling",
        use_container_width=True
    ):

        db_calling_dialog()
