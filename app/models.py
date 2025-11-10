from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List


class RequestCodePayload(BaseModel):
	email: EmailStr


class VerifyCodePayload(BaseModel):
	email: EmailStr
	code: str = Field(min_length=4, max_length=8)


class ChatQuery(BaseModel):
	query: str = Field(min_length=1, max_length=5000)
	token: str


class DocSummarizePayload(BaseModel):
	text: str = Field(min_length=1)
	token: str


class DocKeywordsPayload(BaseModel):
	text: str = Field(min_length=1)
	token: str


class ChatAnswer(BaseModel):
	answer: str
	confidence: float
	source_id: Optional[str] = None


class KeywordResult(BaseModel):
	keywords: List[str]

