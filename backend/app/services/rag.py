from app.core.config import settings

def answer_question(question: str, retrieved: list[dict], history: list[dict] | None = None) -> str:
    if not retrieved:
        return "I couldn't find supporting evidence for this question in your uploaded research library."
    if not settings.openai_api_key:
        raise RuntimeError("Configure OPENAI_API_KEY to generate answers. Search results remain available without it.")
    from openai import OpenAI
    context = "\n\n".join(f"[{i+1}] {item['title']} (pages {item['page_start']}–{item['page_end']})\n{item['content']}" for i, item in enumerate(retrieved))
    messages = [{"role": "system", "content": "Answer only from the supplied passages. If evidence is insufficient, say so. Cite claims using only bracketed passage identifiers [1], [2], etc. Never invent titles or page numbers."}]
    for message in (history or [])[-8:]:
        if message.get("role") in {"user", "assistant"}:
            messages.append({"role": message["role"], "content": message["content"]})
    messages.append({"role": "user", "content": f"Question: {question}\n\nRetrieved evidence:\n{context}"})
    response = OpenAI(api_key=settings.openai_api_key).responses.create(model=settings.openai_model, input=messages)
    return response.output_text
