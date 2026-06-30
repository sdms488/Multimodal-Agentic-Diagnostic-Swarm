import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from unittest.mock import patch, MagicMock


@pytest.fixture(autouse=True)
def mock_settings_env():
    with patch('app.config.get_settings') as mock_settings:
        settings = MagicMock()
        settings.GEMINI_API_KEY = "test-key"
        settings.GEMINI_FLASH_MODEL = "gemini-2.5-flash"
        settings.GEMINI_PRO_MODEL = "gemini-2.5-pro"
        settings.GEMINI_EMBEDDING_MODEL = "text-embedding-004"
        settings.GEMINI_TIMEOUT = 30
        settings.GEMINI_MAX_RETRIES = 3
        settings.GEMINI_RETRY_DELAY = 1
        settings.VECTORSTORE_PATH = "/tmp/test_faiss.faiss"
        settings.VECTORSTORE_DIM = 768
        settings.TOP_K_RETRIEVAL = 5
        settings.FAISS_INDEX_TYPE = "flat"
        settings.FAISS_METRIC = "ip"
        settings.DATABASE_URL = "sqlite:///test.db"
        settings.REDIS_URL = "redis://localhost:6379/0"
        settings.MAX_VIDEO_SIZE_MB = 50
        mock_settings.return_value = settings
        yield settings