from fastapi import APIRouter, HTTPException
from app.models import (
    ChatRequest, ChatResponse,
    ThreadCreate, ThreadUpdate, ThreadOut, ThreadWithMessages,
    ProfileUpdate, ConditionItem, MedicationItem, AllergyItem, ProfileOut,
)
from core import llm, threads, user_profile

router = APIRouter()


# ─────────────────────────────────────────────────────────
#  Chat
# ─────────────────────────────────────────────────────────
@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    thread = threads.get_thread(req.thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    # support multiple possible llm interfaces; avoid direct attribute access
    method = (
        getattr(llm, "chat", None)
        or getattr(llm, "chat_completion", None)
        or getattr(llm, "generate_reply", None)
        or getattr(llm, "generate", None)
    )
    if not method:
        raise HTTPException(status_code=500, detail="LLM chat function not available")
    # attempt to call with common parameter names
    try:
        reply = method(thread_id=req.thread_id, user_message=req.message)
    except TypeError:
        try:
            reply = method(req.thread_id, req.message)
        except TypeError:
            reply = method(req.message)
    return ChatResponse(thread_id=req.thread_id, reply=reply)


# ─────────────────────────────────────────────────────────
#  Threads
# ─────────────────────────────────────────────────────────
@router.post("/threads", response_model=ThreadOut)
def create_thread(body: ThreadCreate):
    return threads.create_thread(title=body.title)


@router.get("/threads", response_model=list[ThreadOut])
def list_threads():
    return threads.list_threads()


@router.get("/threads/{thread_id}", response_model=ThreadWithMessages)
def get_thread(thread_id: str):
    thread = threads.load_thread(thread_id)
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    return thread


@router.patch("/threads/{thread_id}", response_model=ThreadOut)
def update_thread(thread_id: str, body: ThreadUpdate):
    updated = threads.update_thread(thread_id, title=body.title)
    if not updated:
        raise HTTPException(status_code=404, detail="Thread not found")
    return updated


@router.delete("/threads/{thread_id}")
def delete_thread(thread_id: str):
    deleted = threads.delete_thread(thread_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Thread not found")
    return {"detail": "Thread deleted"}


# ─────────────────────────────────────────────────────────
#  User Profile
# ─────────────────────────────────────────────────────────
@router.get("/profile", response_model=ProfileOut)
def get_profile():
    return user_profile.get_profile()


@router.patch("/profile", response_model=ProfileOut)
def update_profile(body: ProfileUpdate):
    return user_profile.update_profile(
        name=body.name, age=body.age, notes=body.notes
    )


@router.post("/profile/conditions", response_model=ProfileOut)
def add_condition(body: ConditionItem):
    user_profile.add_condition(body.condition)
    return user_profile.get_profile()


@router.delete("/profile/conditions/{condition}", response_model=ProfileOut)
def remove_condition(condition: str):
    user_profile.remove_condition(condition)
    return user_profile.get_profile()


@router.post("/profile/medications", response_model=ProfileOut)
def add_medication(body: MedicationItem):
    user_profile.add_medication(body.medication)
    return user_profile.get_profile()


@router.delete("/profile/medications/{medication}", response_model=ProfileOut)
def remove_medication(medication: str):
    user_profile.remove_medication(medication)
    return user_profile.get_profile()


@router.post("/profile/allergies", response_model=ProfileOut)
def add_allergy(body: AllergyItem):
    user_profile.add_allergy(body.allergy)
    return user_profile.get_profile()


@router.delete("/profile/allergies/{allergy}", response_model=ProfileOut)
def remove_allergy(allergy: str):
    user_profile.remove_allergy(allergy)
    return user_profile.get_profile()