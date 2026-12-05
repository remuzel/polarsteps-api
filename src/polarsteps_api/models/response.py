import logging
from typing import Any, Optional

from polarsteps_api.models.base import BaseResponse
from polarsteps_api.models.trip import Trip
from polarsteps_api.models.user import User

logger = logging.getLogger(__name__)


class TripResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        # Only create Trip model if response is successful and data is valid
        if self.is_success and data:
            try:
                self.trip: Optional[Trip] = Trip(**data)
            except Exception as e:
                logger.warning("Failed to serialize TripResponse: %s", e)
                self.trip = None
        else:
            self.trip = None

    @property
    def is_parsed(self) -> bool:
        return self.trip is not None


class UserResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        # Only create UserData model if response is successful and data is valid
        if self.is_success and data:
            try:
                self.user: Optional[User] = User(**data)
            except Exception as e:
                logger.warning("Failed to serialize UserResponse: %s", e)
                self.user = None
        else:
            self.user = None

    @property
    def is_parsed(self) -> bool:
        return self.user is not None
