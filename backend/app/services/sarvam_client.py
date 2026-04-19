import logging
from sarvamai import SarvamAI

logger = logging.getLogger(__name__)


class SarvamAIClient:
    def __init__(self, api_key: str, model: str) -> None:
        self.api_key = api_key
        self.model = model
        if api_key:
            self.client = SarvamAI(api_subscription_key=api_key)
        else:
            self.client = None

    def generate(self, prompt: str, temperature: float, max_tokens: int) -> str:
        if not self.api_key or not self.client:
            raise RuntimeError("Sarvam AI API key is missing. Set SARVAM_API_KEY.")

        try:
            print(f"DEBUG: Calling Sarvam AI with model={self.model}, max_tokens={max_tokens}, temperature={temperature}")
            response = self.client.chat.completions(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                top_p=1.0,
                max_tokens=max_tokens,
            )
            print(f"DEBUG: Sarvam API response received. Type: {type(response)}, Value: {response}")
            print(f"DEBUG: Response dir: {dir(response)}")
            text = self._extract_text(response)
            print(f"DEBUG: Extracted text: {repr(text)}")
            if not text:
                print("ERROR: Empty response extracted from Sarvam API")
                raise RuntimeError("Sarvam AI returned an empty response.")
            print(f"SUCCESS: Generated response of length {len(text)}")
            return text
        except Exception as exc:
            print(f"ERROR in generate: {exc}")
            logger.exception("Sarvam AI API error")
            raise RuntimeError(f"Sarvam AI API call failed: {str(exc)}") from exc

    @staticmethod
    def _extract_text(response) -> str:
        print(f"DEBUG _extract_text: Response type: {type(response)}")
        print(f"DEBUG _extract_text: Response value: {response}")
        
        # Try different response formats
        try:
            # Format 1: Has .choices attribute
            if hasattr(response, "choices"):
                print(f"DEBUG: Found 'choices' attribute")
                if response.choices and len(response.choices) > 0:
                    choice = response.choices[0]
                    print(f"DEBUG: First choice type: {type(choice)}, value: {choice}")
                    
                    # Try .message.content first
                    if hasattr(choice, "message"):
                        print(f"DEBUG: Found 'message' attribute")
                        msg = choice.message
                        
                        # Check for content
                        if hasattr(msg, "content") and msg.content:
                            content = msg.content
                            print(f"DEBUG: Extracted message.content: {content}")
                            return str(content).strip()
                        
                        # Check for reasoning_content (Sarvam AI's extended thinking format)
                        if hasattr(msg, "reasoning_content") and msg.reasoning_content:
                            reasoning = msg.reasoning_content
                            print(f"DEBUG: Extracted message.reasoning_content: {reasoning}")
                            return str(reasoning).strip()
                    
                    # Try .text
                    if hasattr(choice, "text") and choice.text:
                        print(f"DEBUG: Found 'text' attribute: {choice.text}")
                        return str(choice.text).strip()
            
            # Format 2: Direct string response
            if isinstance(response, str):
                print(f"DEBUG: Response is string, returning: {response}")
                return response.strip() if response else ""
            
            # Format 3: Convert to string
            str_response = str(response).strip() if response else ""
            print(f"DEBUG: Converted response to string: {str_response}")
            if str_response and str_response.lower() not in ['none', 'null', '']:
                return str_response
            
            print(f"ERROR: Could not extract text from response")
            return ""
        except Exception as e:
            print(f"ERROR in _extract_text: {e}")
            raise RuntimeError(f"Failed to extract text: {str(e)}") from e

        raise RuntimeError(f"Unexpected Sarvam AI response format. Got: {type(response)}, value: {response}")
