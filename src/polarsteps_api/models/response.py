from typing import Any, Optional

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
            except Exception as e:
                print("Failed to serialize TripResponse: ", e)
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
            except Exception as e:
                print("Failed to serialize UserResponse: ", e)
                self.user = None
        else:
            self.user = None


# Write Operations - Response Models

class CreateTripResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.trip_id: Optional[str] = None
        self.trip: Optional[Trip] = None
        
        if self.is_success and data:
            try:
                self.trip_id = str(data.get("id", ""))
                self.trip = Trip(**data)
            except Exception as e:
                print("Failed to serialize CreateTripResponse: ", e)
                self.trip_id = None
                self.trip = None


class UpdateTripResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.trip_id: Optional[str] = None
        self.trip: Optional[Trip] = None
        
        if self.is_success and data:
            try:
                self.trip_id = str(data.get("id", ""))
                self.trip = Trip(**data)
            except Exception as e:
                print("Failed to serialize UpdateTripResponse: ", e)
                self.trip_id = None
                self.trip = None


class DeleteTripResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.success: bool = self.is_success


class CreateLocationResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.location_id: Optional[str] = None
        self.location_data: Optional[dict[str, Any]] = None
        
        if self.is_success and data:
            try:
                self.location_id = str(data.get("id", ""))
                self.location_data = data
            except Exception as e:
                print("Failed to serialize CreateLocationResponse: ", e)
                self.location_id = None
                self.location_data = None


class CreateStepResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.step_id: Optional[str] = None
        self.step_data: Optional[dict[str, Any]] = None
        
        if self.is_success and data:
            try:
                self.step_id = str(data.get("id", ""))
                self.step_data = data
            except Exception as e:
                print("Failed to serialize CreateStepResponse: ", e)
                self.step_id = None
                self.step_data = None


class UpdateStepResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.step_id: Optional[str] = None
        self.step_data: Optional[dict[str, Any]] = None
        
        if self.is_success and data:
            try:
                self.step_id = str(data.get("id", ""))
                self.step_data = data
            except Exception as e:
                print("Failed to serialize UpdateStepResponse: ", e)
                self.step_id = None
                self.step_data = None


class DeleteStepResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.success: bool = self.is_success


class UploadImageResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.image_url: Optional[str] = None
        self.thumbnail_url: Optional[str] = None
        self.small_thumbnail_url: Optional[str] = None
        
        if self.is_success:
            # S3 upload responses typically return the URL in headers or data
            self.image_url = headers.get("Location") or data.get("url")
            self.thumbnail_url = data.get("thumbnail_url")
            self.small_thumbnail_url = data.get("small_thumbnail_url")


class AddMediaResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.success: bool = data.get("success") == "OK" if isinstance(data, dict) else False


class S3SignatureResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.signed_url: Optional[str] = None
        self.url: Optional[str] = None
        self.s3_object_name: Optional[str] = None
        self.aws_access_key_id: Optional[str] = None
        self.signature: Optional[str] = None
        self.content_type: Optional[str] = None
        self.x_amz_acl: Optional[str] = None
        self.expires: Optional[str] = None
        
        if self.is_success and data:
            try:
                # The API returns 'signed_request' and 'url' fields
                self.signed_url = data.get("signed_request")
                self.url = data.get("url")
                self.s3_object_name = data.get("s3_object_name")
                self.aws_access_key_id = data.get("AWSAccessKeyId")
                self.signature = data.get("Signature")
                self.content_type = data.get("content-type")
                self.x_amz_acl = data.get("x-amz-acl")
                self.expires = data.get("Expires")
            except Exception as e:
                print("Failed to serialize S3SignatureResponse: ", e)


class SetCoverPhotoResponse(BaseResponse):
    def __init__(self, data: Any, status_code: int, headers: dict[str, str]) -> None:
        super().__init__(data, status_code, headers)
        self.success: bool = data.get("success") == "OK" if isinstance(data, dict) else False
