import sys
from typing import Any, Optional

from pydantic import ValidationError

from polarsteps_api.models.base import BaseResponse
from polarsteps_api.models.trip import Trip
from polarsteps_api.models.user import User


class TripResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        # Only create Trip model if response is successful and data is valid
        if self.is_success and data:
            try:
                self.trip: Optional[Trip] = Trip(**data)
            except ValidationError as e:
                print(
                    f"Failed to serialize TripResponse: {e.error_count()} validation errors",
                    file=sys.stderr,
                )
                for err in e.errors()[:5]:  # Show first 5 errors
                    field = ".".join(str(loc) for loc in err["loc"])
                    print(
                        f"  - {field}: {err['type']} - {err['msg']}",
                        file=sys.stderr,
                    )
                self.trip = None
            except Exception as e:
                print(f"Failed to serialize TripResponse: {e}", file=sys.stderr)
                self.trip = None
        else:
            self.trip = None


class UserResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        # Only create UserData model if response is successful and data is valid
        if self.is_success and data:
            try:
                self.user: Optional[User] = User(**data)
            except ValidationError as e:
                print(
                    f"Failed to serialize UserResponse: {e.error_count()} validation errors",
                    file=sys.stderr,
                )
                for err in e.errors()[:5]:  # Show first 5 errors
                    field = ".".join(str(loc) for loc in err["loc"])
                    print(
                        f"  - {field}: {err['type']} - {err['msg']}",
                        file=sys.stderr,
                    )
                self.user = None
            except Exception as e:
                print(f"Failed to serialize UserResponse: {e}", file=sys.stderr)
                self.user = None
        else:
            self.user = None
