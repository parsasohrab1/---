from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, field_validator

Procedure = Literal["public_single","public_two_stage","restricted_single","restricted_two_stage","auction","quotation","direct_award"]
DocType = Literal["registration","guarantee","technical","price"]
def utc(v: datetime) -> str:
    if v.tzinfo is None: raise ValueError("timezone required")
    return v.astimezone(timezone.utc).isoformat(timespec="seconds")
class CaseInput(BaseModel):
    title: str = Field(min_length=3,max_length=200)
    organization: str = Field(min_length=2,max_length=200)
    procedure: Procedure
    deadline: datetime
    estimate_irr: int = Field(gt=0,le=10**16)
    min_technical: int = Field(ge=0,le=100,default=70)
    required_docs: list[DocType] = Field(min_length=1,max_length=4)
    synthetic: Literal[True] = True
    @field_validator("deadline")
    @classmethod
    def tz(cls,v): utc(v); return v
    @field_validator("required_docs")
    @classmethod
    def unique(cls,v):
        if len(v)!=len(set(v)): raise ValueError("duplicate document types")
        return v
class OfferInput(BaseModel):
    supplier: str=Field(min_length=2,max_length=150)
    submitted_at: datetime
    amount_irr: int | None=Field(default=None,gt=0,le=10**16)
    technical_score: int | None=Field(default=None,ge=0,le=100)
    @field_validator("submitted_at")
    @classmethod
    def tz(cls,v): utc(v); return v
class DocumentInput(BaseModel):
    kind: DocType
    name: str=Field(min_length=1,max_length=150)
    content_b64: str=Field(min_length=1,max_length=4_000_000)
    signature_b64: str | None=Field(default=None,max_length=512)
    signer_key_id: str | None=Field(default=None,max_length=80)
class ReviewInput(BaseModel):
    note: str=Field(min_length=10,max_length=2000)
    action: Literal["request_correction","acknowledge","escalate"]
class LoginInput(BaseModel):
    key: str=Field(min_length=12,max_length=256)
