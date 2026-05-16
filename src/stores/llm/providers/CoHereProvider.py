from ..LLM_interface import LLMInterface
from ..LLMenum import LLMEnum,CoHereModelEnum
import logging
import cohere
class CoHereProvider(LLMInterface):
    def __init__(self, api_key: str,
                 default_input_max_characters:int=1000,default_output_max_tokens:int=1000,
                 default_temperature:float=0.1):
        self.api_key = api_key
        self.default_input_max_characters = default_input_max_characters
        self.default_output_max_tokens = default_output_max_tokens
        self.default_temperature = default_temperature
        self.generetion_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None
        self.client = cohere.Client(self.api_key)
        self.logger = logging.getLogger(__name__)
        self.enums = CoHereModelEnum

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
                self.logger.error("CoHere client is not initialized.")
                return None
            if not self.generetion_model_id:
                self.logger.error("Generation model ID is not set.")
                return None
            
            max_output_tockens = max_output_tockens if max_output_tockens is not None else self.default_output_max_tokens
            temperature = temperature if temperature is not None else self.default_temperature
            
            
            response = self.client.chat(
                model=self.generetion_model_id,
                chat_history=chat_history,
                messages=self.process_text(prompt),
                temperature=temperature,
                max_tokens=max_output_tockens
            ) 
            if not response or not response.generations:
                self.logger.error("No response received from CoHere API.")
                return None
            return response.text



    def embed_text(self, text: str,document_type:str=None):
            if not self.client:
                self.logger.error("OpenAI client is not initialized.")
                return None
            if not self.embedding_model_id:
                self.logger.error("Embedding model ID is not set.")
                return None
            input_type=CoHereModelEnum.DOCUMENT
            if document_type=="query":
                input_type=CoHereModelEnum.QUERY

            responce = self.client.embed(
                model=self.embedding_model_id,
                texts=[text],
                input_type=input_type,
                embedding_type=["float"], 
            )
            if not responce or not responce.embeddings or not responce.embeddings.float:
                self.logger.error("No embedding data returned from CoHere.")
                return None
            return responce.embeddings.float[0]   



    def construct_prompt(self, prompt: str, role: str):
            return{
                "role": role,
                "text": self.process_text(prompt)
            }           
