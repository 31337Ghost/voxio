from pydantic import BaseModel, Field


class SpeechRequest(BaseModel):
    model: str = Field(default="qwen3-tts-0.6b")
    input: str
    voice: str = Field(default="default")
    response_format: str = Field(default="wav")
    speed: float = Field(default=1.0, ge=0.25, le=4.0)


class HealthResponse(BaseModel):
    status: str


class ReadyResponse(BaseModel):
    status: str
    model_loaded: bool
    model: str
    voice: str
