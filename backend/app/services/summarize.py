from app.core.config import settings

SECTIONS = ["Research problem", "Research objectives", "Methodology", "Dataset", "Key findings", "Results", "Limitations", "Future research directions"]

def summarize(paper_title: str, passages: list[dict]) -> str:
    if not passages:
        return "No extracted evidence is available for this paper."
    if not settings.openai_api_key:
        raise RuntimeError("Configure OPENAI_API_KEY to generate a grounded summary.")
    from openai import OpenAI
    context = "\n\n".join(f"[{i+1}] pages {p['page_start']}–{p['page_end']}: {p['content']}" for i,p in enumerate(passages))
    prompt = (f"Summarize this research paper using only the supplied evidence: {paper_title}. "
              f"Include exactly these headings: {', '.join(SECTIONS)}. For missing information, state that the document does not clearly provide it. "
              "Cite factual claims using only the evidence identifiers [1], [2], etc. Do not infer results.\n\nEvidence:\n" + context)
    return OpenAI(api_key=settings.openai_api_key).responses.create(model=settings.openai_model, input=prompt).output_text
