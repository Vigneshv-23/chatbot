from __future__ import annotations
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
from pathlib import Path
from .models import (
	RequestCodePayload, VerifyCodePayload, ChatQuery,
	DocSummarizePayload, DocKeywordsPayload, ChatAnswer, KeywordResult,
)
from .auth import request_2fa_code, verify_2fa_code, verify_jwt_token
from .chat import answer_query
from .doc_process import extract_text_from_pdf, summarize_text, extract_keywords
from .profanity import mask_profanity

app = FastAPI(title="Employee Support Chatbot")

# For demo, CORS disabled by default. Enable explicitly if needed.
# app.add_middleware(
# 	CORSMiddleware,
# 	allow_origins=["http://localhost:3000"],
# 	allow_credentials=True,
# 	allow_methods=["*"],
# 	allow_headers=["*"],
# )

ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
	index_path = STATIC_DIR / "index.html"
	if not index_path.exists():
		raise HTTPException(status_code=500, detail="UI not found")
	return HTMLResponse(index_path.read_text(encoding="utf-8"))


@app.post("/auth/request-code")
async def route_request_code(payload: RequestCodePayload):
	request_2fa_code(payload.email)
	return {"ok": True}


@app.post("/auth/verify-code")
async def route_verify_code(payload: VerifyCodePayload):
	token = verify_2fa_code(payload.email, payload.code)
	return {"token": token}


@app.post("/chat/query", response_model=ChatAnswer)
async def route_chat_query(payload: ChatQuery):
	user = verify_jwt_token(payload.token)
	query_masked = mask_profanity(payload.query)
	answer, confidence, source_id = answer_query(query_masked)
	return ChatAnswer(answer=answer, confidence=confidence, source_id=source_id)


@app.post("/docs/upload")
async def route_docs_upload(token: str = Form(...), file: UploadFile = File(...)):
	user = verify_jwt_token(token)
	if file.content_type not in ("application/pdf",):
		raise HTTPException(status_code=400, detail="Only PDF files are supported")
	file_bytes = await file.read()
	text = extract_text_from_pdf(file_bytes)
	return {"text": text[:20000]}  # limit echo to avoid huge payloads


@app.post("/docs/summarize")
async def route_docs_summarize(payload: DocSummarizePayload):
	user = verify_jwt_token(payload.token)
	summary = summarize_text(payload.text)
	return {"summary": summary}


@app.post("/docs/keywords", response_model=KeywordResult)
async def route_docs_keywords(payload: DocKeywordsPayload):
	user = verify_jwt_token(payload.token)
	keywords = extract_keywords(payload.text)
	return KeywordResult(keywords=keywords)

