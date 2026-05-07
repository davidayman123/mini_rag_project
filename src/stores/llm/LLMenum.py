from enum import Enum
class LLMEnum(Enum):
    OPENAI = "OPENAI"
    COHERE = "COHERE"

class OpenAIModelEnum(Enum):
    SYSTEM="SYSTEM"
    USER="USER"
    ASSISTANT="ASSISTANT"