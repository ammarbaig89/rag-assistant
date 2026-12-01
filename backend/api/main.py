from fastapi import FastAPI
from backend.api.routes import router

app = FastAPI(title="LangGraph Corrective RAG Assistant")
app.include_router(router)
