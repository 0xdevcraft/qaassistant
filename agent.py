# Necessary Imports
import csv
try:
    import pandas as pd
except ImportError:
    import sys
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas"])
    import pandas as pd
import math
try:
    import numpy as np
except ImportError:
    import sys
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy"])
    import numpy as np
import os
from langchain_core.output_parsers import StrOutputParser

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.memory import ConversationSummaryMemory
from langchain_openai import ChatOpenAI

# Perform necessary imports for creating agents
from langchain.agents import AgentExecutor, initialize_agent, AgentType
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_message_histories import ChatMessageHistory # Used to store chat history in memory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import OpenAI
import os

## Set the OpenAI API key and model name
Open_API_Key = os.getenv("Open_API_Key")
if not Open_API_Key:
    raise ValueError("Open_API_Key environment variable is not set")

os.environ["OPENAI_API_KEY"] = Open_API_Key
MODEL="gpt-4o-mini"
client = OpenAI(api_key=Open_API_Key)

## Set the Tavily API key
Tavily_API_Key = os.getenv("Tavily_API_Key")
if not Tavily_API_Key:
    raise ValueError("Tavily_API_Key environment variable is not set")
os.environ["TAVILY_API_KEY"] = Tavily_API_Key

## Create the conversational agent


# import the 'tool' decorator
from langchain.tools import tool
from langchain.tools.retriever import create_retriever_tool

# Define a tool for Amazon product search using @tool decorator
@tool
def amazon_product_search(query: str):
    """Search for information about Amazon products.
    For any questions related to Amazon products, this tool must be used."""
    return "Sorry, product search is temporarily unavailable."

# Import necessary classes from LangChain for Tavily integration
from langchain_community.tools.tavily_search import TavilySearchResults

@tool
def search_tavily(query: str):
    """
    Executes a web search using the TavilySearchResults tool.

    Parameters:
        query (str): The search query entered by the user.

    Returns:
        list: A list of search results containing answers, raw content, and images.
    """
    search_tool = TavilySearchResults(
        max_results=3,  # Number of results to return
        include_raw_content=True,  # Include the full content of the pages
        include_images=False,  # Don't include images in results
        search_depth="advanced"  # Use advanced search for more detailed results
    )
    return search_tool.invoke({"query": query})
    

# Configure the prompt template for the agent
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful AI assistant that can search for information about products and general topics."),
    ("human", "{input}")
])

## Create a list of tools: retriever_tool and search_tool
tools = [
    amazon_product_search,  # Tool for searching Amazon product information
    search_tavily  # Tool for general web search
]

# Initialize OpenAI model with streaming enabled
# Streaming allows tokens to be processed in real-time, reducing response latency.
summary_llm = ChatOpenAI(model='gpt-4o-mini', temperature=0, streaming=True)

# Enable memory optimization with ConversationSummaryMemory
# This ensures that older conversations are summarized instead of keeping full history,
# preventing excessive context length that slows down responses.
summary_memory = ConversationSummaryMemory(
    llm=summary_llm,  # Use the same LLM for summarization
    return_messages=True,  # Return memory as messages
    memory_key="chat_history"  # Key to store chat history
)

# Create an agent using the OpenAI functions agent
from langchain.agents import initialize_agent, AgentType

# Create and configure the agent
summary_agent_executor = initialize_agent(
    tools=tools,
    llm=summary_llm,
    agent=AgentType.OPENAI_FUNCTIONS,
    memory=summary_memory,
    verbose=True,  # Enable verbose output for debugging
    handle_parsing_errors=True  # Gracefully handle parsing errors
)



# Building an UI for the chatbot with agents
import gradio as gr

# Initialize session-based chat history
session_memory = {}

def get_memory(session_id):
    """Fetch or create a chat history instance for a given session."""
    if session_id not in session_memory:
        session_memory[session_id] = ChatMessageHistory()
    return session_memory[session_id]

# Wrap agent with session-based chat history
agent_with_chat_history = RunnableWithMessageHistory(
    summary_agent_executor,
    get_memory,
    input_messages_key="input",
    history_messages_key="chat_history"
)

# Define function for Gradio interface
def chat_with_agent(user_input, session_id):
    """Processes user input and maintains session-based chat history."""
    memory = get_memory(session_id)  # Fetch chat history for the session
    #memory.clear()
    # Invoke the agent with session memory
    response = agent_with_chat_history.invoke(
        {"input": user_input, "chat_history": memory.messages},
        config={"configurable": {"session_id": session_id}}
    )

    # Extract only the 'output' field from the response
    if isinstance(response, dict) and "output" in response:
        return response["output"]  # Return clean text response
    else:
        return "Error: Unexpected response format"

# Create Gradio app interface
with gr.Blocks() as app:
    gr.Markdown("# 🤖 Review Genie - Agents & ReAct Framework")
    gr.Markdown("Enter your query below and get AI-powered responses with session memory.")

    with gr.Row():
        input_box = gr.Textbox(label="Enter your query:", placeholder="Ask something...")
        output_box = gr.Textbox(label="Response:", lines=10)

    submit_button = gr.Button("Submit")

    submit_button.click(chat_with_agent, inputs=input_box, outputs=output_box)

# Launch the Gradio app
app.launch(debug=True, share=True)
