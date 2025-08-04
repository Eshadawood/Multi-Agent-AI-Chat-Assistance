import uvicorn
from fastapi import FastAPI
from api.Routes import router  # Ensure the path matches your project structure

app = FastAPI(title="Multi-Agent System with Memory")

# Register the router with prefix /api
app.include_router(router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
