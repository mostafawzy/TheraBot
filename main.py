from fastapi import FastAPI 
from dotenv import load_dotenv  
from models import ChatRequest, ChatResponse 
from crisis import check_for_crisis, SAFE_RESPONSE
from chat_engine import get_responce
from logger import log_caht
from doc_engine import query_documents
from fastapi.middleware.cors import CORSMiddleware


load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to the Mental Health Chatbot API"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_request: ChatRequest):
    session_id = chat_request.session_id
    user_query = chat_request.query

    # Check for crisis keywords
    is_crisis = check_for_crisis(user_query)
    if is_crisis:
        response = SAFE_RESPONSE
    else:
        # First, try to get a response from the document engine
        doc_response = query_documents(user_query)
        if doc_response and "I don't know" not in doc_response:
            response = doc_response
        else:
            # Fallback to chat engine if document engine doesn't have a good answer
            response = get_responce(session_id, user_query)

    # Log the chat interaction
    log_caht(session_id, user_query, response, is_crisis)

    return {"response" :response}


@app.post("/doc-chat")
async def doc_chat_endpoint(chat_request: ChatRequest):
    user_query = chat_request.query   

    # Get response from document engine
    response = query_documents(user_query)

    return {"response" :response}