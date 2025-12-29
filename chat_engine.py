import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory

from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable not set.")

# Initialize the LLM
llm = ChatGroq(
    temperature=0.7,
    model_name="llama-3.3-70b-versatile" # Ensure this model name is valid in Groq, otherwise try "llama3-70b-8192" or similar
)

# Store memory sessions per user
store = {}

def get_session_history(session_id: str) -> BaseChatMessageHistory:
    """Retrieves or creates the chat history for a given session ID."""
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

# Create a prompt template that includes a placeholder for history
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant."),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}"),
    ]
)

# Create the chain
runnable = prompt | llm

# Wrap the chain with Message History
with_message_history = RunnableWithMessageHistory(
    runnable,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

def get_responce(session_id: str, user_query: str) -> str:
    # Invoke the chain with the session_id configuration
    response = with_message_history.invoke(
        {"input": user_query},
        config={"configurable": {"session_id": session_id}}
    )
    
    # Response is an AIMessage; extract text
    return response.content