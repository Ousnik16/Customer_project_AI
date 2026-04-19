from typing import Literal


def _format_docs(docs: list[dict[str, str]]) -> str:
    if not docs:
        return "No relevant policy documents found."

    lines: list[str] = []
    for index, doc in enumerate(docs, start=1):
        lines.append(f"{index}. {doc['title']}: {doc['content']}")
    return "\n".join(lines)


def build_prompt(
    query: str,
    mode: Literal["strict", "friendly"],
    docs: list[dict[str, str]],
) -> tuple[str, float, int]:
    docs_text = _format_docs(docs)

    if mode == "strict":
        prompt = (
            "You are a professional customer support assistant.\n"
            "Use ONLY the provided policy context.\n"
            "Do not add extra assumptions.\n\n"
            f"Context:\n{docs_text}\n\n"
            f"Customer Issue:\n{query}\n\n"
            "Give a clear and concise response."
        )
        return prompt, 0.2, 150

    prompt = (
        "You are a polite and empathetic support agent.\n"
        "Use the policy context but respond in a friendly tone.\n\n"
        f"Context:\n{docs_text}\n\n"
        f"Customer Issue:\n{query}"
    )
    return prompt, 0.7, 200
