from .LLMenum import LLMEnum,OpenAIModelEnum,CoHereModelEnum,GeminiModelEnum,documentTypeEnum
from .providers import OpenAIProvider,CoHereProvider,GeminiProvider,HuggingFaceProvider
from helpers.config import get_settings
from helpers import config
class LLM_Provider_Factory:
    def __init__(self,config:dict):
        self.config = config
    def create_provider(self, provider:str):
        if provider==LLMEnum.OPENAI.value:
            return OpenAIProvider(
                api_key=self.config.OPENAI_API_KEY,
                api_url=self.config.OPENAI_API_URL,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )
        if provider==LLMEnum.COHERE.value:
            
            return CoHereProvider(
                api_key=self.config.COHERE_API_KEY,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )
        if provider==LLMEnum.GEMINI.value:
            return GeminiProvider(
                api_key=self.config.GEMINI_API_KEY,
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )
        if provider==LLMEnum.HUGGINGFACE.value:
            return HuggingFaceProvider(
                default_input_max_characters=self.config.INPUT_DEFAULT_MAX_CHARACTERS,
                default_output_max_tokens=self.config.GENERATION_DEFAULT_MAX_TOKENS,
                default_temperature=self.config.GENERATION_DEFAULT_TEMPERATURE
            )
        raise ValueError(f"Unknown LLM provider: {provider}. Supported providers: {', '.join([e.value for e in LLMEnum])}")