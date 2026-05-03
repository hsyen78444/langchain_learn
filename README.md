# LangChain Learning Project

This project is a small hands-on learning app built with LangChain, LangGraph, FastAPI, and Alibaba Cloud OSS. The goal was to practice building an AI-powered backend that can chat with a user, keep conversation state, and support image uploads for ingredient-based cooking assistance.

## What I built

I used this project to learn how to combine several pieces into one working application:

- A FastAPI backend that exposes chat and file-upload endpoints.
- A LangChain agent that acts like a personal chef.
- Streaming chat responses so the frontend can receive output as it is generated.
- Persistent conversation history with LangGraph Postgres checkpointing.
- Image upload support through Alibaba Cloud OSS presigned URLs.
- A static frontend served from the same app for local development.

## Main idea

The app is designed around a personal chef assistant. A user can send a text prompt, optionally include an image of ingredients, and the backend sends that request to a LangChain agent. The agent can search recipes with Tavily, reason about ingredients, and return structured cooking suggestions.

## Project structure

- `app/main.py` boots the FastAPI app, enables CORS, mounts static files, and registers routes.
- `app/api/v1/chat.py` exposes chat streaming and conversation history endpoints.
- `app/api/v1/oss.py` generates OSS presigned upload URLs for images.
- `app/agents/personal_chef.py` contains the LangChain agent logic and recipe workflow.
- `app/models/schemas.py` defines the request schema used by the chat API.
- `app/common/logger.py` configures logging for the application.

## Features I practiced

### 1. LangChain agent setup

I learned how to create an agent with a system prompt, connect tools, and stream partial responses back to the client.

### 2. Tool usage

The agent can use `TavilySearch` to look up recipe ideas based on the ingredients provided by the user.

### 3. Stateful conversations

I used LangGraph Postgres checkpointing so chat history can be stored and retrieved by `thread_id`.

### 4. Image upload flow

The backend generates presigned OSS URLs so the frontend can upload image files directly to cloud storage instead of sending large files through the chat API.

### 5. FastAPI service design

I practiced building separate API routes for chat, message history, and upload preparation, while also serving the static frontend from the same application.

## API endpoints

- `GET /api/v1/oss/presign?filename=...` returns a presigned OSS upload URL and public access URL.
- `POST /api/v1/chat/stream` starts a streamed chat response.
- `GET /api/v1/chat/messages?thread_id=...` returns stored conversation history.
- `DELETE /api/v1/chat/messages?thread_id=...` clears a conversation thread.

## Environment variables

Create a `.env` file with the keys used by the app, such as:

- `DASHSCOPE_API_KEY`
- `DASHSCOPE_BASE_URL`
- `TAVILY_API_KEY`
- `OSS_ACCESS_KEY_ID`
- `OSS_ACCESS_KEY_SECRET`
- `OSS_BUCKET`

## Run locally

1. Activate your virtual environment.
2. Start the app:

```powershell
python -m app.main
```

If you want hot reload during development, run:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```