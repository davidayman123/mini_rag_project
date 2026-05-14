from enum import Enum
class LLMEnum(Enum):
    OPENAI = "OPENAI"
    COHERE = "COHERE"
    GEMINI = "GEMINI"
    HUGGINGFACE = "HUGGINGFACE"
class OpenAIModelEnum(Enum):
    SYSTEM="system"
    USER="user"
    ASSISTANT="assistant"
class CoHereModelEnum(Enum):
    SYSTEM="SYSTEM"
    USER="USER"
    ASSISTANT="CHATBOT"
    DOCUMENT="search_document"
    QUERY="search_query"
class GeminiModelEnum(str, Enum):
    USER = "user"
    ASSISTANT = "model"   # Gemini uses "model" instead of "assistant"
    SYSTEM = "system"       
class documentTypeEnum(Enum):
    DOCUMENT = "document"
    QUERY = "query"     