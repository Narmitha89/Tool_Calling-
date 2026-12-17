
import os
import json
import traceback

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from supabase import create_client
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

# ---------------- CONFIGURATION ----------------

load_dotenv()

app = FastAPI(title="AI Tool Calling Application")

# Supabase connection
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_PUBLISHABLE_KEY")
)

TABLE_NAME = os.getenv("SUPABASE_TABLE")

# Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

# Tavily Search
tavily = TavilySearch(
    max_results=5
)

# ---------------- WEB SEARCH TOOL ----------------

@tool
def web_search_tool(query: str):
    """
    Search the internet for information
    related to the user's query.
    """

    result = tavily.invoke({
        "query": query
    })

    return json.dumps(result, default=str)


# ---------------- SUPABASE DATABASE TOOL ----------------

@tool
def database_tool(query: str):
    """
    Fetch records from the configured Supabase table
    to answer the user's database question.
    """

    response = (
        supabase
        .table(TABLE_NAME)
        .select("*")
        .limit(100)
        .execute()
    )

    records = response.data

    return json.dumps(records, default=str)


# ---------------- REQUEST MODEL ----------------

class QueryRequest(BaseModel):
    query: str


# ---------------- WEB SEARCH API ----------------

@app.post("/websearch")
def websearch(request: QueryRequest):

    try:

        # Call LangChain Web Search Tool
        search_result = web_search_tool.invoke({
            "query": request.query
        })

        # Generate meaningful answer using Groq
        response = llm.invoke(
            f"""
            Answer the user's question using these web search results.

            Question: {request.query}

            Search Results:
            {search_result}

            Give a clear and meaningful answer.
            """
        )

        return {
            "answer": response.content
        }

    except Exception as e:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ---------------- DATABASE API ----------------

@app.post("/db-query")
def db_query(request: QueryRequest):

    try:

        # Call LangChain Supabase Tool
        database_result = database_tool.invoke({
            "query": request.query
        })

        # Generate meaningful answer using Groq
        response = llm.invoke(
            f"""
            Answer the user's question using the following
            Supabase database records.

            User Question:
            {request.query}

            Database Records:
            {database_result}

            Instructions:
            1. Answer only using the given records.
            2. Do not invent information.
            3. If the answer is unavailable, say so.
            4. Present the answer clearly.
            """
        )

        return {
            "answer": response.content
        }

    except Exception as e:
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ---------------- HOME API ----------------

@app.get("/")
def home():

    return {
        "message": "AI Tool Calling Backend is running!"
    }
