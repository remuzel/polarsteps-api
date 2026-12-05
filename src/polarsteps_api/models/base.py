from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Optional
from zoneinfo import ZoneInfo


def parse_timestamp(v: Any) -> Any:
    """Normalise an ISO datetime string or unix timestamp to a unix timestamp."""
    if isinstance(v, str):
        try:
            return datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
        except ValueError:
            # Leave it to pydantic to accept or reject
            return v
    if isinstance(v, (int, float)) and v < 0:
        raise ValueError("Timestamp cannot be negative")
    return v


def local_datetime(timestamp: float, timezone_id: Optional[str]) -> datetime:
    """Datetime in the given timezone, or the machine's if missing or unknown."""
    try:
        tz = ZoneInfo(timezone_id) if timezone_id else None
    except (KeyError, ValueError):
        tz = None
    return datetime.fromtimestamp(timestamp, tz)


class BaseRequest(ABC):
    def __init__(self, headers: Optional[dict[str, str]] = None):
        self.headers = headers or {}

    @abstractmethod
    def get_endpoint(self) -> str:
        pass

    @abstractmethod
    def get_method(self) -> str:
        pass


class BaseResponse:
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]):
        self.data = data
        self.status_code = status_code
        self.headers = headers

    @property
    def is_success(self) -> bool:
        return 200 <= self.status_code < 400

    @property
    def is_error(self) -> bool:
        return not self.is_success
