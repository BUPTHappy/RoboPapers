from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "RoboPapers API"
    app_env: str = "dev"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/robopapers"
    redis_url: str = "redis://localhost:6379/0"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-5"
    pipeline_api_key: str = "dev-pipeline-key"
    github_repo: str = ""
    gh_pat: str = ""


settings = Settings()

