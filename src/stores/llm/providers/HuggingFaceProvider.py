from ..LLM_interface import LLMInterface
import logging
import torch
from sentence_transformers import SentenceTransformer
from transformers import pipeline
from typing import List, Union
class HuggingFaceProvider(LLMInterface):
    def __init__(self, 
                 default_input_max_characters: int = 1000, 
                 default_output_max_tokens: int = 1000,
                 default_temperature: float = 0.1):
        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature
        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None
        self.generation_model = None
        self.embedding_model = None
        self.logger = logging.getLogger(__name__)

    def _get_device(self) -> str:
        """Use CUDA only when a supported GPU (compute capability >= 7.0) is available."""
        if torch.cuda.is_available() and torch.cuda.get_device_capability()[0] >= 7:
            return "cuda"
        return "cpu"

    def set_generation_model(self, model_id: str):
        """Load generation model from HuggingFace"""
        try:
            self.generation_model_id = model_id
            device_index = 0 if self._get_device() == "cuda" else -1
            self.generation_model = pipeline("text-generation", model=model_id, device=device_index)
            self.logger.info(f"Generation model {model_id} loaded successfully")
        except Exception as e:
            self.logger.error(f"Failed to load generation model {model_id}: {str(e)}")
            self.generation_model = None

    def set_embedding_model(self, model_id: str, embedding_size: int):
        """Load embedding model from HuggingFace"""
        try:
            self.embedding_model_id = model_id
            self.embedding_size = embedding_size
            device = self._get_device()
            self.embedding_model = SentenceTransformer(model_id, device=device)
            self.logger.info(f"Embedding model {model_id} loaded successfully on {device}")
        except Exception as e:
            self.logger.error(f"Failed to load embedding model {model_id}: {str(e)}")
            self.embedding_model = None

    def process_text(self, text: str):
        """Process and truncate text"""
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, max_output_tockens: int = None,
                      temperature: float = None, chat_history: list = []):
        """Generate text using HuggingFace model"""
        if not self.generation_model:
            self.logger.error("HuggingFace generation model is not initialized.")
            return None
        if not self.generation_model_id:
            self.logger.error("Generation model ID is not set.")
            return None

        max_output_tockens = max_output_tockens if max_output_tockens is not None else self.default_output_max_tokens
        temperature = temperature if temperature is not None else self.default_temperature

        try:
            processed_prompt = self.process_text(prompt)
            response = self.generation_model(
                processed_prompt,
                max_length=max_output_tockens,
                temperature=temperature,
                do_sample=True
            )
            
            if not response or len(response) == 0:
                self.logger.error("No response data returned from HuggingFace.")
                return None
            
            return response[0]["generated_text"]
        except Exception as e:
            self.logger.error(f"Error generating text: {str(e)}")
            return None

    def embed_text(self, text: str, document_type: str = None):
        """Generate embeddings using HuggingFace model"""
        if not self.embedding_model:
            self.logger.error("HuggingFace embedding model is not initialized.")
            return None
        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None

        try:
            processed_text = self.process_text(text)
            embedding = self.embedding_model.encode(processed_text)
            
            if embedding is None or len(embedding) == 0:
                self.logger.error("No embedding data returned from HuggingFace.")
                return None
            
            return embedding.tolist()
        except Exception as e:
            self.logger.error(f"Error generating embedding: {str(e)}")
            return None

    def construct_prompt(self, prompt: str, role: str):
        """Construct prompt for HuggingFace"""
        return {
            "role": role,
            "content": self.process_text(prompt)
        }
