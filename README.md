## Employee Support Chatbot (HR/IT) with 2FA, Document Processing, and Profanity Filter

This project provides a FastAPI-based chatbot for a large public sector organization use case:
- HR/IT FAQ chatbot with TF-IDF retrieval
- Document processing: PDF text extraction, summarization (extractive), keyword extraction
- 2FA (email-code) authentication with short-lived JWT sessions
- Profanity filter using a system-maintained dictionary
- Simple web UI
- Scalable to 5+ concurrent users; response target under 5 seconds

### Features
- Chat:
  - Retrieves best matching answer from curated HR/IT FAQs using TF-IDF cosine similarity
  - Falls back to a generic response if confidence is low
- Documents:
  - Upload PDF, extract text
  - Summarize extracted text (LexRank extractive summarization via sumy)
  - Extract keywords (YAKE)
- Security:
  - 2FA via email codes; JWT session after verification
  - Profanity filter (masking) based on dictionary file
  - CORS disabled by default; enable only for trusted origins
- Performance:
  - All endpoints async and fast text operations
  - Guidance to run with multiple workers and enable caching

### Tech Stack
- FastAPI, Uvicorn
- scikit-learn (TF-IDF)
- sumy (LexRank summarization)
- yake (keyword extraction)
- PyPDF2 (PDF text)
- python-jose (JWT)

### Requirements
- Python 3.10+
- SMTP credentials for 2FA email (optional; console fallback)

### Setup
1) Create and activate a virtual environment:
```
python -m venv .venv
.venv\\Scripts\\activate
```

2) Install dependencies:
```
pip install -r requirements.txt
```

3) Create a `.env` file:
```
JWT_SECRET=change_me_to_a_long_random_string
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your_smtp_user
SMTP_PASS=your_smtp_password
SMTP_FROM=bot@example.com
ALLOW_CONSOLE_EMAIL_FALLBACK=true
```
If SMTP is not available, set `ALLOW_CONSOLE_EMAIL_FALLBACK=true` and omit SMTP settings.

4) Run the server (development):
```
uvicorn app.main:app --reload
```

5) Production-like (5+ users):
```
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 3
```
On most machines, 3 workers will comfortably support 5+ concurrent users for these workloads.

### Usage
- Open UI at: `http://localhost:8000`
- Flow:
  1) Enter email and request 2FA code
  2) Enter code to receive session token (stored in browser memory by the UI)
  3) Use Chat tab to ask HR/IT questions
  4) Use Documents tab to upload a PDF and summarize/extract keywords

### Performance & Response Time
- Typical requests complete in 100–1500 ms on a laptop.
- Summarization and keyword extraction are usually < 2 seconds for 8–10 page PDFs; very long documents may take longer.
- If you need to ensure < 5 seconds strictly:
  - Limit input text for summarization to first ~15,000 characters (already applied)
  - Increase workers: `--workers 4`
  - Consider enabling caching (e.g., `functools.lru_cache` on FAQ model build)

### Profanity Filter
- File: `data/profanity.txt` (one word per line)
- Currently masks offensive words (e.g., `s****`) in both incoming prompts and outgoing answers.

### FAQ Content
- File: `data/sample_faq.json`
- Includes sample HR, IT, and Events entries. Extend/replace with public sample content.

### API (selected)
- `POST /auth/request-code` → send 2FA email code
- `POST /auth/verify-code` → verify code, issue JWT
- `POST /chat/query` → body: `{ "query": "...", "token": "..." }`
- `POST /docs/upload` → multipart file + `token`
- `POST /docs/summarize` → body: `{ "text": "...", "token": "..." }`
- `POST /docs/keywords` → body: `{ "text": "...", "token": "..." }`

### Security Notes
- JWT expires in 2 hours by default; adjust in `app/config.py`.
- Email codes expire in 10 minutes; rate-limited per email.
- Replace the profanity dictionary with your organization’s standard list.
- For production, set strong `JWT_SECRET` and secure SMTP credentials.
- Enable HTTPS and restrict CORS.

### License
For hackathon/demo purposes. Replace sample FAQ and profanity list with organization-approved material before production use.


