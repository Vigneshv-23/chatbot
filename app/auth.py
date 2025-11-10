from __future__ import annotations
import smtplib
import secrets
import time
from email.mime.text import MIMEText
from typing import Dict, Tuple
from jose import jwt
from fastapi import HTTPException, status
from .config import (
	JWT_SECRET, JWT_ALG, JWT_EXPIRE,
	SMTP_HOST, SMTP_PASS, SMTP_PORT, SMTP_USER, SMTP_FROM,
	ALLOW_CONSOLE_EMAIL_FALLBACK, TWO_FA_CODE_EXPIRE_MINUTES,
	TWO_FA_RATE_LIMIT_PER_MINUTE,
)

# In-memory stores for demo purposes
_email_codes: Dict[str, Tuple[str, float]] = {}  # email -> (code, expiry_ts)
_rate_limit: Dict[str, Tuple[int, float]] = {}   # email -> (count, window_start_ts)


def _send_email_smtp(to_email: str, subject: str, body: str) -> None:
	if not SMTP_HOST or not SMTP_USER or not SMTP_PASS:
		if ALLOW_CONSOLE_EMAIL_FALLBACK:
			print(f"[2FA EMAIL] To: {to_email}\nSubject: {subject}\n\n{body}")
			return
		raise HTTPException(status_code=500, detail="Email service not configured")
	msg = MIMEText(body, "plain", "utf-8")
	msg["Subject"] = subject
	msg["From"] = SMTP_FROM
	msg["To"] = to_email
	with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
		server.starttls()
		server.login(SMTP_USER, SMTP_PASS)
		server.sendmail(SMTP_FROM, [to_email], msg.as_string())


def request_2fa_code(email: str) -> None:
	now = time.time()
	# simple per-minute rate limit
	count, window_start = _rate_limit.get(email, (0, now))
	if now - window_start >= 60:
		count, window_start = 0, now
	count += 1
	_rate_limit[email] = (count, window_start)
	if count > TWO_FA_RATE_LIMIT_PER_MINUTE:
		raise HTTPException(status_code=429, detail="Too many requests, try again later")
	code = f"{secrets.randbelow(1000000):06d}"
	expiry_ts = now + TWO_FA_CODE_EXPIRE_MINUTES * 60
	_email_codes[email] = (code, expiry_ts)
	_send_email_smtp(email, "Your Chatbot 2FA Code", f"Your verification code is: {code}\nIt expires in {TWO_FA_CODE_EXPIRE_MINUTES} minutes.")


def verify_2fa_code(email: str, code: str) -> str:
	now = time.time()
	record = _email_codes.get(email)
	if not record:
		raise HTTPException(status_code=400, detail="No code requested for this email")
	stored_code, expiry_ts = record
	if now > expiry_ts:
		del _email_codes[email]
		raise HTTPException(status_code=400, detail="Code expired")
	if code != stored_code:
		raise HTTPException(status_code=400, detail="Invalid code")
	# Successful verification; issue JWT
	del _email_codes[email]
	exp_seconds = int(JWT_EXPIRE.total_seconds())
	payload = {"sub": email, "exp": int(now) + exp_seconds}
	return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def verify_jwt_token(token: str) -> str:
	try:
		payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
		email = payload.get("sub")
		if not email:
			raise HTTPException(status_code=401, detail="Invalid token")
		return email
	except Exception:
		raise HTTPException(status_code=401, detail="Invalid or expired token")

