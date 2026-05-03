import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat
from app.api.v1 import oss
from app.common.logger import setup_logging

# init logging
setup_logging()

# init FastAPI
app = FastAPI(
    title="Personal Chef API",
    description="Your Personal Chef",
    version="0.1.0"
)

# 1. setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # production should specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. 
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
app.include_router(oss.router, prefix="/api/v1", tags=["OSS"])

# 3. serve frontend static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

# frontend fallback for SPA
@app.get("/{path:path}", include_in_schema=False)
async def serve_frontend(path: str):
    # if the path starts with "api/", return 404 JSON response instead of serving index.html
    if path.startswith("api/"):
        from fastapi.responses import JSONResponse
        return JSONResponse({"error": "Not Found"}, status_code=404)
    # if file exists, serve it, else serve index.html for SPA
    file_path = os.path.join(static_dir, path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)
    # else return index.html（SPA fallback）
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Your Personal Chef is ready!", "status": "ok"}


if __name__ == "__main__":
    import uvicorn
    # Run command: python -m app.main
    uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=True)