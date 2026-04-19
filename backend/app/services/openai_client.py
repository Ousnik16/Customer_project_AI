import httpx


class OpenAIClient:
    def __init__(self, api_key: str, api_url: str, model: str) -> None:
        self.api_key = api_key
        self.api_url = api_url
        self.model = model

    async def generate(self, prompt: str, temperature: float, max_tokens: int) -> str:
        if not self.api_key:
            raise RuntimeError("OpenAI API key is missing. Set PRIS_OPENAI_API_KEY.")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()

        return self._extract_text(data)

    @staticmethod
    def _extract_text(data: dict) -> str:
        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            first = choices[0]
            if isinstance(first, dict):
                message = first.get("message")
                if isinstance(message, dict) and isinstance(message.get("content"), str):
                    return message["content"].strip()
                if isinstance(first.get("text"), str):
                    return first["text"].strip()

        if isinstance(data.get("output_text"), str):
            return data["output_text"].strip()
        if isinstance(data.get("response"), str):
            return data["response"].strip()
        if isinstance(data.get("generated_text"), str):
            return data["generated_text"].strip()

        raise RuntimeError("Unexpected OpenAI response format.")