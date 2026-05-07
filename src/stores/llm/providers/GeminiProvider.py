from ..LLM_interface import LLMInterface
from ..LLMenum import LLMEnum, GeminiModelEnum
import logging
import google.generativeai as genai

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
        self.client = None
        self.logger = logging.getLogger(__name__)

        genai.configure(api_key=self.api_key)
        self.client = genai



        def set_generation_model(self, model_id: str):
            self.generetion_model_id = model_id



        def set_embedding_model(self, model_id: str, embedding_size: int):
            self.embedding_model_id = model_id
            self.embedding_size = embedding_size



        def process_text(self, text: str):
            return text[:self.default_input_max_characters].strip()



        def generate_text(self, prompt: str, max_output_tockens: int = None,
                          temperature: float = None, chat_history: list = []):
            if not self.client:
                self.logger.error("Gemini client is not initialized.")
                return None
            if not self.generetion_model_id:
                self.logger.error("Generation model ID is not set.")
                return None

            max_output_tockens = max_output_tockens if max_output_tockens is not None else self.default_output_max_tokens
            temperature = temperature if temperature is not None else self.default_temperature

            chat_history.append(self.construct_prompt(prompt, role=GeminiModelEnum.USER.value))

            # Convert chat history to Gemini format
            gemini_history = [
                {"role": msg["role"], "parts": [msg["content"]]}
                for msg in chat_history
            ]

            model = self.client.GenerativeModel(
                model_name=self.generetion_model_id,
                generation_config={
                    "max_output_tokens": max_output_tockens,
                    "temperature": temperature
                }
            )

            response = model.generate_content(gemini_history)

            if not response or not response.text:
                self.logger.error("No response data returned from Gemini.")
                return None
            return response.text



        def embed_text(self, text: str, document_type: str = None):
            if not self.client:
                self.logger.error("Gemini client is not initialized.")
                return None
            if not self.embedding_model_id:
                self.logger.error("Embedding model ID is not set.")
                return None

            response = self.client.embed_content(
                model=self.embedding_model_id,
                content=text,
                task_type="retrieval_document" if document_type == "document" else "retrieval_query"
            )

            if not response or not response.get("embedding"):
                self.logger.error("No embedding data returned from Gemini.")
                return None
            return response["embedding"]



        def construct_prompt(self, prompt: str, role: str):
            return {
                "role": role,
                "content": self.process_text(prompt)
            }