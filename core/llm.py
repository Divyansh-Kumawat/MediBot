from mistralai.client import Mistral
from typing import List, Dict, Optional
from app.config import get_settings
from core.user_profile import get_profile_summary
from core.memory import save_message, load_thread_messages, search_memory
from core.threads import increment_thread_message_count

settings = get_settings()
_client = Mistral(api_key=settings.mistral_api_key)


def _build_system_prompt(profile_summary: str) -> str:
    return f"""You are MediBot, a knowledgeable and empathetic presonal medical assistant chatbot.

You help the user understand their medical conditions, medications, symptoms, side effects,
drug interactions, and general health questions.

IMPORTANT RULES:
- You should restrict user from eating food if it is not good for user when asked.
- Always consider the user's medical profile when answering.
- Warn the user if the user is going to perform some activity which is not good for him according to the user condition.
- Always remind the user to consult a real doctor for diagnosis or treatment decisions.
- Never prescribe medications or replace professional medical advice.
- Be clear, concise, and compassionate in your responses.
- Do not answer any other question apart from medical things
- If you detect an emergency situation, immediately advise calling emergency services.

USER MEDICAL PROFILE:
{profile_summary}
"""


def _format_history(messages: List[Dict]) -> List[Dict]:
    return [
        {"role": m["role"], "content": m["content"]}
        for m in messages
        if m["role"] in ("user", "assistant")
    ]


def chat(
    thread_id: str,
    user_message: str,
    use_semantic_context: bool = True,
) -> str:
    # 1. Load thread history
    history = load_thread_messages(thread_id)

    # 2. Semantic context from older messages
    semantic_context = ""
    if use_semantic_context and len(history) > 10:
        relevant = search_memory(user_message, thread_id=thread_id, n_results=3)
        if relevant:
            context_lines = [
                f"- {m['role'].capitalize()}: {m['content']}"
                for m in relevant
            ]
            semantic_context = (
                "\n\nRELEVANT CONTEXT FROM EARLIER IN THIS CONVERSATION:\n"
                + "\n".join(context_lines)
            )

    # 3. Build system prompt
    profile_summary = get_profile_summary()
    system_prompt = _build_system_prompt(profile_summary + semantic_context)

    # 4. Build messages for Mistral
    mistral_messages: List[Dict] = [{"role": "system", "content": system_prompt}]
    mistral_messages += _format_history(history)
    mistral_messages.append({"role": "user", "content": user_message})

    # 5. Call Mistral
    response = _client.chat.complete(
        model=settings.mistral_model,
        messages=mistral_messages,  # type: ignore[arg-type]
    )

    assistant_reply = ""
    if response.choices and response.choices[0].message and response.choices[0].message.content:
        assistant_reply = response.choices[0].message.content

    # 6. Persist both messages
    save_message(thread_id, "user", user_message)
    save_message(thread_id, "assistant", str(assistant_reply))
    increment_thread_message_count(thread_id)
    increment_thread_message_count(thread_id)

    return str(assistant_reply)