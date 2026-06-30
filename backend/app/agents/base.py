import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from pydantic import BaseModel

from app.services.gemini import GeminiService

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    def __init__(self, gemini: Optional[GeminiService] = None):
        self.gemini = gemini or GeminiService()

    @abstractmethod
    def analyze(self, state: Any) -> BaseModel:
        raise NotImplementedError

    def _call_gemini(self, prompt: str, model: Optional[str] = None) -> str:
        return self.gemini.ask(prompt, model=model)

    def _parse_json(self, response: str) -> dict:
        try:
            data = json.loads(response)
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, ValueError):
            pass
        return {}


def node_factory(agent: BaseAgent, name: str, state_key: str):
    def node(state: Any) -> Dict[str, Any]:
        try:
            result = agent.analyze(state)
            update: Dict[str, Any] = {"agents_invoked": state.agents_invoked + [name]}
            if state_key:
                update[state_key] = result
            else:
                payload = result.model_dump() if hasattr(result, "model_dump") else result
                if isinstance(payload, dict):
                    update.update(payload)
            return update
        except Exception as exc:
            logger.warning("%s failed: %s", name, exc)
            error_update: Dict[str, Any] = {
                "errors": state.errors + [f"{name}: {exc}"],
                "agents_invoked": state.agents_invoked + [name],
            }
            if state_key:
                error_update[state_key] = None
            return error_update
    return node
