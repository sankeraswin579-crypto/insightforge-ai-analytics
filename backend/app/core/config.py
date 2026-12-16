from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "InsightForge AI"

    # Database
    database_url: str = "sqlite:///./insightforge.db"

    # API
    cors_origins: str = "http://localhost:5173"
    max_upload_mb: int = 15

    # AI
    ai_provider: str = "local"
    ai_api_key: str = ""
    ai_model: str = ""
    ai_base_url: str = "https://api.openai.com/v1"

    # Storage
    storage_backend: str = "local"
    azure_storage_connection_string: str = ""
    azure_storage_account_url: str = ""
    azure_storage_container: str = "insightforge-datasets"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def cors_origin_list(self):
        return [
            x.strip()
            for x in self.cors_origins.split(",")
            if x.strip()
        ]


settings = Settings()