import chromadb
import json
from pathlib import Path
from typing import List, Dict, Optional
from app.config import get_settings

settings = get_settings()

_client = chromadb.PersistentClient(
    path=str(Path(settings.chroma_persist_dir).resolve())
)

_collection = _client.get_or_create_collection(name="user_profile")

USER_ID = "default_user"


def _get_profile() -> Dict:
    result = _collection.get(ids=[USER_ID], include=["metadatas"])
    if result["ids"] and result["metadatas"]:
        meta = dict(result["metadatas"][0])  # copy to plain dict — fixes Pylance error
        return {
            "name": str(meta.get("name", "")),
            "age": str(meta.get("age", "")),
            "conditions": json.loads(str(meta.get("conditions", "[]"))),
            "medications": json.loads(str(meta.get("medications", "[]"))),
            "allergies": json.loads(str(meta.get("allergies", "[]"))),
            "notes": str(meta.get("notes", "")),
        }
    return {
        "name": "",
        "age": "",
        "conditions": [],
        "medications": [],
        "allergies": [],
        "notes": "",
    }


def _save_profile(profile: Dict) -> None:
    meta = {
        "name": str(profile.get("name", "")),
        "age": str(profile.get("age", "")),
        "conditions": json.dumps(profile.get("conditions", [])),
        "medications": json.dumps(profile.get("medications", [])),
        "allergies": json.dumps(profile.get("allergies", [])),
        "notes": str(profile.get("notes", "")),
    }
    existing = _collection.get(ids=[USER_ID])
    if existing["ids"]:
        _collection.update(ids=[USER_ID], metadatas=[meta], documents=["user_profile"])
    else:
        _collection.add(ids=[USER_ID], metadatas=[meta], documents=["user_profile"], embeddings=[[0.0] * 384])


def get_profile() -> Dict:
    return _get_profile()


def update_profile(
    name: Optional[str] = None,
    age: Optional[str] = None,
    notes: Optional[str] = None,
) -> Dict:
    profile = _get_profile()
    if name is not None:
        profile["name"] = name
    if age is not None:
        profile["age"] = str(age)
    if notes is not None:
        profile["notes"] = notes
    _save_profile(profile)
    return profile


def add_condition(condition: str) -> List[str]:
    profile = _get_profile()
    if condition.strip() not in profile["conditions"]:
        profile["conditions"].append(condition.strip())
        _save_profile(profile)
    return profile["conditions"]


def remove_condition(condition: str) -> List[str]:
    profile = _get_profile()
    profile["conditions"] = [c for c in profile["conditions"] if c != condition]
    _save_profile(profile)
    return profile["conditions"]


def add_medication(medication: str) -> List[str]:
    profile = _get_profile()
    if medication.strip() not in profile["medications"]:
        profile["medications"].append(medication.strip())
        _save_profile(profile)
    return profile["medications"]


def remove_medication(medication: str) -> List[str]:
    profile = _get_profile()
    profile["medications"] = [m for m in profile["medications"] if m != medication]
    _save_profile(profile)
    return profile["medications"]


def add_allergy(allergy: str) -> List[str]:
    profile = _get_profile()
    if allergy.strip() not in profile["allergies"]:
        profile["allergies"].append(allergy.strip())
        _save_profile(profile)
    return profile["allergies"]


def remove_allergy(allergy: str) -> List[str]:
    profile = _get_profile()
    profile["allergies"] = [a for a in profile["allergies"] if a != allergy]
    _save_profile(profile)
    return profile["allergies"]


def get_profile_summary() -> str:
    p = _get_profile()
    lines = []
    if p["name"] or p["age"]:
        lines.append(f"Patient: {p['name']}, Age: {p['age']}")
    if p["conditions"]:
        lines.append(f"Conditions: {', '.join(p['conditions'])}")
    if p["medications"]:
        lines.append(f"Medications: {', '.join(p['medications'])}")
    if p["allergies"]:
        lines.append(f"Allergies: {', '.join(p['allergies'])}")
    if p["notes"]:
        lines.append(f"Notes: {p['notes']}")
    return "\n".join(lines) if lines else "No medical profile set up yet."