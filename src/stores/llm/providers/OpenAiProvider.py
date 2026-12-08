from ..LLM_interface import LLMInterface
from ..LLMenum import LLMEnum,OpenAIModelEnum
import logging
from openai import OpenAI, NotFoundError
from typing import List,Union
class OpenAIProvider(LLMInterface):
    def __init__(self, api_key: str,api_url:str=None,
                 default_input_max_characters:int=1000,default_output_max_tokens:int=1000,
                 default_temperature:float=0.1):
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature
        self.generetion_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None
        client_kwargs = {"api_key": self.api_key}
        if self.api_url:
            client_kwargs["base_url"] = self.api_url
        self.client = OpenAI(**client_kwargs)
        self.logger = logging.getLogger(__name__)
        self.enums = OpenAIModelEnum
    
    def set_generation_model(self, model_id: str):
        self.generetion_model_id = model_id
    
    def set_embedding_model(self, model_id: str,embedding_size:int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()
    
    def generate_text(self, prompt: str,max_output_tockens:int=None,
    temperature:float=None,chat_history:list=[]):
        if not self.client:
            self.logger.error("OpenAI client is not initialized.")
            return None
        if not self.generetion_model_id:
            self.logger.error("Generation model ID is not set.")
            return None
        max_output_tockens = max_output_tockens if max_output_tockens is not None else self.default_output_max_tokens
        temperature = temperature if temperature is not None else self.default_temperature
        chat_history.append(self.construct_prompt(prompt,role=OpenAIModelEnum.USER.value))
        try:
            response = self.client.chat.completions.create(
                model=self.generetion_model_id,
                messages=chat_history,
                max_tokens=max_output_tockens,
                temperature=temperature
            )
        except NotFoundError as exc:
            # For Ollama-compatible endpoints, retry with ":latest" once when users pass a bare model name.
            if self.api_url and "localhost:11434" in self.api_url and ":" not in self.generetion_model_id:
                fallback_model = f"{self.generetion_model_id}:latest"
                self.logger.warning(
                    "Model '%s' not found. Retrying with '%s'.",
                    self.generetion_model_id,
                    fallback_model,
                )
                try:
                    response = self.client.chat.completions.create(
                        model=fallback_model,
                        messages=chat_history,
                        max_tokens=max_output_tockens,
                        temperature=temperature
                    )
                    self.generetion_model_id = fallback_model
                except Exception as retry_exc:
                    self.logger.error("Model lookup failed after fallback retry: %s", retry_exc)
                    return None
            else:
                self.logger.error("Model '%s' was not found: %s", self.generetion_model_id, exc)
                return None
        except Exception as exc:
            self.logger.error("OpenAI generation request failed: %s", exc)
            return None
        if not response or not response.choices or len(response.choices) == 0 or not response.choices[0].message:
            self.logger.error("No response data returned from OpenAI.")
            return None
        message = response.choices[0].message
        return message.content if hasattr(message, "content") else message["content"]

    def embed_text(self, text:Union[str,List[str]],document_type:str=None):
        if not self.client:
            self.logger.error("OpenAI client is not initialized.")
            return None
        if isinstance(text,str):
                    text=[text]
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None
        response = self.client.embeddings.create(
            input=text,
            model=self.embedding_model_id,
        )
        if not response or not response.data or len(response.data) == 0 or not response.data[0].embedding:
            self.logger.error("No embedding data returned from OpenAI.")
            return None
        return [rec.embedding for rec in response.data]

    def construct_prompt(self, prompt: str, role: str):
        return{
            "role": role,
            "content":prompt
        }
    