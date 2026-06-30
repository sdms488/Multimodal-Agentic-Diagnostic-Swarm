from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    APP_NAME: str = "diagnostic-swarm"
    APP_VERSION: str = "0.1.0"
    DEBUG: str | bool = False
    LOG_LEVEL: str = "INFO"

    # API
    API_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost:5432/diagnostic_swarm"
    DB_ECHO: bool = False
    SYNC_DATABASE_PATH: str = "./data/diagnostic.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Auth
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Gemini
    GEMINI_API_KEY: str | None = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_FLASH_MODEL: str = "gemini-2.5-flash"
    GEMINI_PRO_MODEL: str = "gemini-2.5-pro"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"
    GEMINI_TIMEOUT: int = 90
    GEMINI_MAX_RETRIES: int = 3
    GEMINI_RETRY_DELAY: float = 1.0

    # FAISS / Vector Store
    VECTORSTORE_PATH: str = "./data/vectorstore/index.faiss"
    VECTORSTORE_DIM: int = 768
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RETRIEVAL: int = 5
    FAISS_INDEX_TYPE: str = "hnsw"
    FAISS_METRIC: str = "ip"
    FAISS_HNSW_M: int = 32
    FAISS_HNSW_EF_CONSTRUCTION: int = 100
    FAISS_HNSW_EF_SEARCH: int = 50

    # File Storage
    UPLOAD_DIR: str = "./data/uploads"
    REPORT_DIR: str = "./data/reports"
    MAX_UPLOAD_SIZE_MB: int = 50
    MAX_VIDEO_SIZE_MB: int = 200
    VIDEO_FRAME_INTERVAL: int = 5

    # Workers / Jobs
    WORKER_CONCURRENCY: int = 4
    JOB_TTL_SECONDS: int = 3600

    # LangGraph
    LANGGRAPH_CHECKPOINT_DB: str = "sqlite:///./data/langgraph_checkpoints.db"


settings = Settings()


def get_settings() -> Settings:
    return settings
