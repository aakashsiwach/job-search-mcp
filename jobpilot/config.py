from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "JobPilot MCP"
    environment: str = "development"
    default_country: str = "India"
    default_location: str = "Gurugram"
    jobspy_sites: str = "naukri,linkedin,indeed"
    mcp_auth_token: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
