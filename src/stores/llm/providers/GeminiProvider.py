from ..LLM_interface import LLMInterface
from ..LLMenum import LLMEnum, GeminiModelEnum
import logging
import requests

class GeminiProvider(LLMInterface):
    def __init__(self, api_key: str,
                 default_input_max_characters: int = 1000, default_output_max_tokens: int = 1000,
                 default_temperature: float = 0.1):
        self.api_key = api_key
        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature
        self.generetion_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None
        self.logger = logging.getLogger(__name__)
        self.enums = GeminiModelEnum
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    def set_generation_model(self, model_id: str):
        self.generetion_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, max_output_tockens: int = None,
                      temperature: float = None, chat_history: list = []):
        if not self.generetion_model_id:
            self.logger.error("Generation model ID is not set.")
            return None

        max_output_tockens = max_output_tockens if max_output_tockens is not None else self.default_output_max_tokens
        temperature = temperature if temperature is not None else self.default_temperature

        chat_history.append(self.construct_prompt(prompt, role=GeminiModelEnum.USER.value))

        # Convert chat history to Gemini REST format
        contents = [
            {"role": msg["role"], "parts": [{"text": msg["content"]}]}
            for msg in chat_history
        ]

        payload = {
            "contents": contents,
            "generationConfig": {
                "maxOutputTokens": max_output_tockens,
                "temperature": temperature
            }
        }

        url = f"{self.base_url}/models/{self.generetion_model_id}:generateContent?key={self.api_key}"

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            self.logger.error(f"Error generating text: {str(e)}")
            return None

    def embed_text(self, text: str, document_type: str = None):
        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None

        task_type = "retrieval_document" if document_type == "document" else "retrieval_query"

        payload = {
            "model": f"models/{self.embedding_model_id}",
            "content": {"parts": [{"text": text}]},
            "taskType": task_type
        }

        url = f"{self.base_url}/models/{self.embedding_model_id}:embedContent?key={self.api_key}"

        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["embedding"]["values"]
        except Exception as e:
            self.logger.error(f"Error generating embedding: {str(e)}")
            return None

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self.process_text(prompt)
        }