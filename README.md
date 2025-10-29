# QA Assistant

A Question-Answering Assistant built using LangChain that combines vector search and web search capabilities to provide comprehensive answers.

## Features

- Hybrid search approach using FAISS vector store and Tavily web search
- Memory-optimized conversation handling with ConversationSummaryMemory
- Web interface built with Gradio
- Session-based chat history management

## Prerequisites

- Python 3.11+
- OpenAI API key
- Tavily API key

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/qaassistant.git
cd qaassistant
```

2. Install the required packages:
```bash
pip install -r requirements.txt
```

3. Set up your environment variables:
```bash
export Open_API_Key="your-openai-api-key"
export Tavily_API_Key="your-tavily-api-key"
```

## Usage

Run the assistant:
```bash
python agent.py
```

The web interface will be available at `http://127.0.0.1:7860`

## Project Structure

- `agent.py`: Main application file containing the QA agent implementation
- `vec_store/`: Directory containing FAISS vector store for local search
- `requirements.txt`: List of Python dependencies

## Architecture

The system uses a hybrid approach combining:
1. Local vector search using FAISS for product information
2. Web search using Tavily API for general queries
3. Memory management using LangChain's ConversationSummaryMemory
4. ReAct-style agent for reasoning and tool selection

## License

[Add your chosen license here]