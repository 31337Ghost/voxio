from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    host: str = "0.0.0.0"
    port: int = 8000
    model_name: str = "qwen3-tts-0.6b"
    default_voice: str = "default"
    log_level: str = "INFO"
    preload_model: bool = False
    max_input_chars: int = 2000

    # MLX backend settings
    mlx_model_repo: str = "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16"
    mlx_qwen_voice: str = "serena"
    mlx_language: str = "Auto"


settings = Settings()
