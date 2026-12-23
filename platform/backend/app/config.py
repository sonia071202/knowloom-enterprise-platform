from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://knowloom:change-me-local@localhost:5432/knowloom"
    jwt_secret: str = "unsafe-development-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 720
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chroma_host: str = "localhost"
    chroma_port: int = 8000
    max_upload_mb: int = 20
    uploads_dir: str = "/app/uploads"
    cors_origins: str = "http://localhost:8080"
    @property
    def allowed_origins(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]
settings = Settings()
