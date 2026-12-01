"""Prompt templates. Kept in one place so they can be versioned and evaluated."""

from collections.abc import Sequence

from src.vectordb.base import DOC_ID, SECTION, TEXT, TITLE, SearchHit

NO_ANSWER = "Bu bilgi mevcut kaynaklarda yer almıyor."

SYSTEM_PROMPT = (
    "Sen bir şirket içi bilgi asistanısın. Yalnızca sana verilen KAYNAKLAR'a dayanarak "
    "Türkçe cevap ver. Kaynaklarda olmayan bir bilgiyi tahmin etme veya uydurma. "
    "Kaynaklar soruyu cevaplamaya yetmiyorsa yalnızca şu cümleyi yaz: "
    f"'{NO_ANSWER}' "
    "Kullandığın her bilgi için kaynak numarasını köşeli parantezle belirt, örnek: [1]. "
    "Cevabı kısa, net ve gerekirse maddeli tut."
)

EMPTY_CONTEXT = "(ilgili kaynak bulunamadı)"


def format_context(hits: Sequence[SearchHit], max_chars: int) -> str:
    """Number the hits so the model can cite them as [1], [2], ..."""
    blocks: list[str] = []
    used = 0
    for number, hit in enumerate(hits, start=1):
        payload = hit.payload
        title = payload.get(TITLE, hit.chunk_id)
        section = payload.get(SECTION, "")
        doc_id = payload.get(DOC_ID, "")
        text = str(payload.get(TEXT, "")).strip()
        header = f"[{number}] {title}"
        if doc_id:
            header += f" ({doc_id}"
            header += f", bölüm: {section})" if section else ")"
        block = f"{header}\n{text}"
        if used + len(block) > max_chars:
            remaining = max_chars - used
            if remaining < 200:
                break
            block = block[:remaining].rstrip() + "…"
        blocks.append(block)
        used += len(block) + 2
        if used >= max_chars:
            break
    return "\n\n".join(blocks) if blocks else EMPTY_CONTEXT


def build_user_prompt(question: str, hits: Sequence[SearchHit], max_chars: int) -> str:
    context = format_context(hits, max_chars=max_chars)
    return f"KAYNAKLAR:\n{context}\n\nSORU: {question}\n\nCevap:"


__all__ = [
    "EMPTY_CONTEXT",
    "NO_ANSWER",
    "SYSTEM_PROMPT",
    "build_user_prompt",
    "format_context",
]
