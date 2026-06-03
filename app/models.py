from pydantic import BaseModel
from typing import List, Optional


# ─────────────────────────────────────────────────────────
#  Chat
# ─────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    thread_id: str
    message: str


class ChatResponse(BaseModel):
    thread_id: str
    reply: str


# ─────────────────────────────────────────────────────────
#  Threads
# ─────────────────────────────────────────────────────────
class ThreadCreate(BaseModel):
    title: Optional[str] = None


class ThreadUpdate(BaseModel):
    title: str


class ThreadOut(BaseModel):
    thread_id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int


class ThreadWithMessages(ThreadOut):
    messages: List[dict]


# ─────────────────────────────────────────────────────────
#  User Profile
# ─────────────────────────────────────────────────────────
class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[str] = None
    notes: Optional[str] = None


class ConditionItem(BaseModel):
    condition: str


class MedicationItem(BaseModel):
    medication: str


class AllergyItem(BaseModel):
    allergy: str


class ProfileOut(BaseModel):
    name: str
    age: str
    conditions: List[str]
    medications: List[str]
    allergies: List[str]
    notes: str