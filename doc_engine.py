import os
import glob
import faiss
import numpy as np
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer

load_dotenv()

# 1. Configure the LLM (Native Groq Client)
groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError("GROQ_API_KEY not found")

client = Groq(api_key=groq_api_key)

# 2. Configure the Embedding Model
# We use the native SentenceTransformer library here
embed_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
EMBEDDING_DIM = 384  # The dimension size for all-MiniLM-L6-v2

# 3. Load Documents
# Simple loader: reads all files in 'data' directory as strings
if not os.path.exists("data"):
    os.makedirs("data")
    print("Created 'data' directory. Please put your documents there.")

documents = []
doc_filenames = []

print("Loading documents...")
for filepath in glob.glob("data/*"):
    # Skipping directories, reading only files
    if os.path.isfile(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
                if text.strip(): # Skip empty files
                    documents.append(text)
                    doc_filenames.append(filepath)
        except Exception as e:
            print(f"Skipped {filepath}: {e}")

if not documents:
    print("No documents found in /data. Please add text files.")
else:
    # 4. Create Embeddings & Build FAISS Index
    print("Embedding documents...")
    # Convert list of text to vectors
    doc_vectors = embed_model.encode(documents)
    
    # Create FAISS Index (L2 Distance)
    # We must convert to float32 for FAISS
    index = faiss.IndexFlatL2(EMBEDDING_DIM) 
    index.add(np.array(doc_vectors).astype('float32'))
    print(f"Index built with {index.ntotal} documents.")

def query_documents(user_query: str) -> str:
    if index.ntotal == 0:
        return "No documents indexed."

    # A. Embed the User Query
    query_vector = embed_model.encode([user_query])
    
    # B. Search FAISS for the nearest 2 documents
    k = 2 
    distances, indices = index.search(np.array(query_vector).astype('float32'), k)
    
    # C. Retrieve the text context
    retrieved_context = []
    for i in indices[0]:
        if i != -1: # FAISS returns -1 if not enough neighbors found
            retrieved_context.append(documents[i])
    
    context_str = "\n\n".join(retrieved_context)
    
    # D. Construct the Prompt
    prompt = f"""
    You are a helpful assistant. Use the provided context to answer the user's question.
    
    Context:
    {context_str}
    
    Question: 
    {user_query}
    """
    
    # E. Send to Groq
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="llama-3.3-70b-versatile",
    )
    
    return chat_completion.choices[0].message.content

# Example Usage
if __name__ == "__main__":
    # Test only if docs exist
    if documents:
        response = query_documents("What is discussed in the documents?")
        print("\n--- Response ---\n")
        print(response)