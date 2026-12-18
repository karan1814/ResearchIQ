from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://researchiq_user:change-me-locally@localhost:5433/researchiq"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    upload_dir: str = "./storage"
    max_upload_mb: int = 30
    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k: int = 6
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
