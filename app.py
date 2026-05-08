from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import uvicorn

# Import our custom modules!
from index import index_repository, collection
from rag import generate_answer

app = FastAPI(title="GitHub Repository Explainer API")

# Enable CORS for the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models for the API
class IndexRequest(BaseModel):
    repo_url: str

class AskRequest(BaseModel):
    question: str

@app.post("/api/index")
async def api_index_repo(req: IndexRequest):
    try:
        # Check if the repo URL is somewhat valid
        if not req.repo_url.startswith("http"):
            raise HTTPException(status_code=400, detail="Invalid GitHub URL")
            
        print(f"API Request to index: {req.repo_url}")
        
        # Clear the old database so we don't mix codebases!
        # A simple hack for now is deleting the items from the collection
        existing_ids = collection.get()['ids']
        if existing_ids:
            collection.delete(ids=existing_ids)
            print(f"Cleared {len(existing_ids)} old chunks from DB.")
            
        # Run our Phase 3 indexing pipeline
        index_repository(req.repo_url)
        
        # Get the new count
        count = collection.count()
        return {"status": "success", "message": f"Successfully indexed repository into {count} chunks!"}
        
    except Exception as e:
        print(f"Error indexing: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/ask")
async def api_ask_question(req: AskRequest):
    try:
        if not req.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty.")
            
        # Check if we have indexed anything
        if collection.count() == 0:
            raise HTTPException(status_code=400, detail="No repository has been indexed yet! Please index a repo first.")
            
        print(f"API Request to answer: '{req.question}'")
        
        # Run our Phase 5 RAG pipeline
        answer = generate_answer(req.question)
        
        return {"status": "success", "answer": answer}
        
    except Exception as e:
        print(f"Error answering: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/reset")
async def api_reset_session():
    try:
        existing_ids = collection.get()['ids']
        if existing_ids:
            collection.delete(ids=existing_ids)
            print(f"Session cleared. Deleted {len(existing_ids)} chunks.")
        return {"status": "success", "message": "Session successfully cleared!"}
    except Exception as e:
        print(f"Error resetting session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# We will serve our sleek frontend from the 'public' folder
# Serve the built React frontend
if not os.path.exists("frontend/dist"):
    print("Warning: frontend/dist not found. Please run 'npm run build' in the frontend folder.")
else:
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    print(f"Starting FastAPI server on http://0.0.0.0:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
