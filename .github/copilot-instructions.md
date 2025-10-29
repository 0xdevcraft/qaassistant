# AI Assistant Development Guidelines

## Project Overview
This is a Question-Answering Assistant built using LangChain, combining vector search and web search capabilities. The system uses a hybrid approach with local vector storage (FAISS) and external search tools (Tavily) to provide comprehensive answers.

## Core Components
- **Vector Store**: Located at `vec_store/index.faiss`, used for storing and retrieving embeddings
- **Main Agent**: Defined in `agent.py`, implements a ReAct-style conversational agent with memory optimization
- **Search Tools**: 
  - Amazon product search tool (local vector retrieval)
  - Tavily web search integration (external search)

## Key Dependencies
```
langchain-openai     # OpenAI integration
faiss-cpu           # Vector storage
tavily-python       # Web search capabilities
```

## Critical Workflows

### Environment Setup
The system requires two API keys:
```python
os.environ["OPENAI_API_KEY"] = os.getenv("Open_API_Key")
os.environ["TAVILY_API_KEY"] = os.getenv("Tavily_API_Key")
```

### Agent Configuration Patterns
1. Memory Management:
   ```python
   summary_memory = ConversationSummaryMemory(llm=summary_llm, return_messages=True)
   ```
   Always use ConversationSummaryMemory to prevent context overflow in long conversations.

2. Tool Registration:
   Use the @tool decorator for new search tools:
   ```python
   @tool
   def custom_search(query: str):
       """Tool description here - always include clear docstring"""
   ```

### Vector Store Integration
- Vector store is pre-built and loaded from `./vec_store/index.faiss`
- Use OpenAIEmbeddings for consistency with existing embeddings
- Always set `allow_dangerous_deserialization=True` when loading FAISS index

## Common Patterns
1. All tools should have descriptive docstrings that explain when to use them
2. Use streaming=True for OpenAI models to optimize response latency
3. Keep model temperature=0 for consistent, deterministic responses
4. Use ReAct-style prompts from langchain hub for agent creation

## Integration Points
- OpenAI API: Used for embeddings and chat completion
- Tavily API: Integrated for web search capabilities
- FAISS: Local vector store integration

## Data Flow
1. User query → ReAct Agent
2. Agent decides between:
   - Local vector search (Amazon products)
   - Web search (Tavily)
3. Results combined with conversation memory
4. Final response generated through LLM

This implementation focuses on providing accurate, context-aware responses while maintaining conversation history efficiently through summary-based memory management.