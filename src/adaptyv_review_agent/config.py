from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    adaptyv_base_url: str = "http://localhost:8000"
    adaptyv_api_token: str = "mock-token"

    mistral_api_key: str = ""
    mistral_model: str = "mistral-small-latest"
    mistral_base_url: str = "https://api.mistral.ai/v1"

    enable_instrumentation: bool = False
    enable_sensitive_data: bool = False
    enable_console_exporters: bool = False


def get_settings() -> Settings:
    return Settings()
