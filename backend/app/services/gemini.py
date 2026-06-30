import time
import logging
from typing import Optional, List
from google import genai
from google.genai import types
from PIL import Image
from pathlib import Path

from app.config import get_settings

logger = logging.getLogger(__name__)


class GeminiService:
    def __init__(self, api_key: Optional[str] = None):
        settings = get_settings()
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.flash_model = settings.GEMINI_FLASH_MODEL
        self.pro_model = settings.GEMINI_PRO_MODEL
        self.embedding_model = settings.GEMINI_EMBEDDING_MODEL
        self.timeout = settings.GEMINI_TIMEOUT
        self.max_retries = settings.GEMINI_MAX_RETRIES
        self.retry_delay = settings.GEMINI_RETRY_DELAY

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required")

        self._client = genai.Client(api_key=self.api_key)

    def ask(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_instruction: Optional[str] = None,
    ) -> str:
        model_name = model or self.flash_model
        for attempt in range(self.max_retries):
            try:
                config = None
                if system_instruction:
                    config = types.GenerateContentConfig(system_instruction=system_instruction)
                response = self._client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                return (response.text or "").strip()
            except Exception as e:
                logger.warning(
                    "Gemini ask attempt %d/%d failed: %s",
                    attempt + 1,
                    self.max_retries,
                    e,
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
        return ""

    def ask_with_image(
        self,
        prompt: str,
        image_path: str,
        model: Optional[str] = None,
    ) -> str:
        model_name = model or self.flash_model
        for attempt in range(self.max_retries):
            try:
                img = Image.open(image_path)
                response = self._client.models.generate_content(
                    model=model_name,
                    contents=[prompt, img],
                )
                return (response.text or "").strip()
            except Exception as e:
                logger.warning(
                    "Gemini vision attempt %d/%d failed: %s",
                    attempt + 1,
                    self.max_retries,
                    e,
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
        return ""

    def ask_with_video(
        self,
        prompt: str,
        video_path: str,
        model: Optional[str] = None,
    ) -> str:
        model_name = model or self.flash_model
        for attempt in range(self.max_retries):
            try:
                video_file = Path(video_path)
                if not video_file.exists():
                    raise FileNotFoundError(f"Video file not found: {video_path}")

                uploaded_file = self._client.files.upload(file=str(video_file))

                max_wait = 120
                start = time.time()
                while uploaded_file.state.name == "PROCESSING":
                    if time.time() - start > max_wait:
                        raise TimeoutError("Video processing timed out")
                    time.sleep(2)
                    uploaded_file = self._client.files.get(name=uploaded_file.name)

                if uploaded_file.state.name != "ACTIVE":
                    raise ValueError(
                        f"Video file processing failed: {uploaded_file.state.name}"
                    )

                response = self._client.models.generate_content(
                    model=model_name,
                    contents=[uploaded_file, prompt],
                )
                return (response.text or "").strip()
            except Exception as e:
                logger.warning(
                    "Gemini video attempt %d/%d failed: %s",
                    attempt + 1,
                    self.max_retries,
                    e,
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
        return ""

    def ask_with_images(
        self,
        prompt: str,
        image_paths: List[str],
        model: Optional[str] = None,
    ) -> str:
        model_name = model or self.flash_model
        for attempt in range(self.max_retries):
            try:
                contents = [prompt]
                for path in image_paths:
                    if Path(path).exists():
                        contents.append(Image.open(path))
                response = self._client.models.generate_content(
                    model=model_name,
                    contents=contents,
                )
                return (response.text or "").strip()
            except Exception as e:
                logger.warning(
                    "Gemini multi-image attempt %d/%d failed: %s",
                    attempt + 1,
                    self.max_retries,
                    e,
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
        return ""

    def generate_embedding(self, text: str) -> List[float]:
        for attempt in range(self.max_retries):
            try:
                result = self._client.models.embed_content(
                    model=self.embedding_model,
                    contents=text,
                )
                return result.embeddings[0].values
            except Exception as e:
                logger.warning(
                    "Gemini embedding attempt %d/%d failed: %s",
                    attempt + 1,
                    self.max_retries,
                    e,
                )
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
        return []

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        try:
            result = self._client.models.embed_content(
                model=self.embedding_model,
                contents=texts,
            )
            return [emb.values for emb in result.embeddings]
        except Exception as e:
            logger.warning("Gemini batch embedding failed, falling back to single: %s", e)
            results: List[List[float]] = []
            for text in texts:
                emb = self.generate_embedding(text)
                results.append(emb)
            return results

    def __call__(self, prompt: str, **kwargs) -> str:
        return self.ask(prompt, **kwargs)
