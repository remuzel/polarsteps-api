from typing import Any, Optional
from datetime import datetime

from polarsteps_api.models.base import BaseRequest


class GetTripRequest(BaseRequest):
    def __init__(self, trip_id: str, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.trip_id = trip_id

    def get_endpoint(self) -> str:
        return f"/trips/{self.trip_id}"

    def get_method(self) -> str:
        return "GET"


class GetUserByUsernameRequest(BaseRequest):
    def __init__(self, username: str, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.username = username

    def get_endpoint(self) -> str:
        return f"/users/byusername/{self.username}"

    def get_method(self) -> str:
        return "GET"


# Write Operations - Trip Management

class CreateTripRequest(BaseRequest):
    def __init__(
        self,
        name: str,
        start_date: str,
        end_date: str,
        timezone_id: str,
        summary: Optional[str] = None,
        visibility: int = 0,
        **kwargs: Any
    ) -> None:
        body = {
            "name": name,
            "start_date": start_date,
            "end_date": end_date,
            "timezone_id": timezone_id,
            "visibility": visibility
        }
        if summary:
            body["summary"] = summary
        
        super().__init__(body=body, **kwargs)

    def get_endpoint(self) -> str:
        return "/trips"

    def get_method(self) -> str:
        return "POST"


class UpdateTripRequest(BaseRequest):
    def __init__(
        self,
        trip_id: str,
        name: Optional[str] = None,
        summary: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        timezone_id: Optional[str] = None,
        visibility: Optional[int] = None,
        **kwargs: Any
    ) -> None:
        body = {}
        if name is not None:
            body["name"] = name
        if summary is not None:
            body["summary"] = summary
        if start_date is not None:
            body["start_date"] = start_date
        if end_date is not None:
            body["end_date"] = end_date
        if timezone_id is not None:
            body["timezone_id"] = timezone_id
        if visibility is not None:
            body["visibility"] = visibility
        
        super().__init__(body=body, **kwargs)
        self.trip_id = trip_id

    def get_endpoint(self) -> str:
        return f"/api/trips/{self.trip_id}"

    def get_method(self) -> str:
        return "PUT"


class DeleteTripRequest(BaseRequest):
    def __init__(self, trip_id: str, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.trip_id = trip_id

    def get_endpoint(self) -> str:
        return f"/api/trips/{self.trip_id}"

    def get_method(self) -> str:
        return "DELETE"


# Write Operations - Location Management

class CreateLocationRequest(BaseRequest):
    def __init__(
        self,
        name: str,
        country_code: str,
        lat: float,
        lon: float,
        detail: Optional[str] = None,
        full_detail: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        body = {
            "name": name,
            "country_code": country_code,
            "lat": lat,
            "lon": lon
        }
        if detail:
            body["detail"] = detail
        if full_detail:
            body["full_detail"] = full_detail
        
        super().__init__(body=body, **kwargs)

    def get_endpoint(self) -> str:
        return "/locations"

    def get_method(self) -> str:
        return "POST"


# Write Operations - Step Management

class CreateStepRequest(BaseRequest):
    def __init__(
        self,
        trip_id: str,
        location_id: str,
        name: str,
        start_time: str,
        creation_time: str,
        timezone_id: str,
        description: Optional[str] = None,
        step_type: int = 1,
        **kwargs: Any
    ) -> None:
        body = {
            "trip_id": trip_id,
            "location_id": location_id,
            "name": name,
            "start_time": start_time,
            "creation_time": creation_time,
            "timezone_id": timezone_id,
            "type": step_type
        }
        if description:
            body["description"] = description
        
        super().__init__(body=body, **kwargs)

    def get_endpoint(self) -> str:
        return "/steps"

    def get_method(self) -> str:
        return "POST"


class UpdateStepRequest(BaseRequest):
    def __init__(
        self,
        step_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        start_time: Optional[str] = None,
        timezone_id: Optional[str] = None,
        **kwargs: Any
    ) -> None:
        body = {}
        if name is not None:
            body["name"] = name
        if description is not None:
            body["description"] = description
        if start_time is not None:
            body["start_time"] = start_time
        if timezone_id is not None:
            body["timezone_id"] = timezone_id
        
        super().__init__(body=body, **kwargs)
        self.step_id = step_id

    def get_endpoint(self) -> str:
        return f"/api/steps/{self.step_id}"

    def get_method(self) -> str:
        return "PUT"


class DeleteStepRequest(BaseRequest):
    def __init__(self, step_id: str, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.step_id = step_id

    def get_endpoint(self) -> str:
        return f"/api/steps/{self.step_id}"

    def get_method(self) -> str:
        return "DELETE"


# Write Operations - Media Management

class UploadImageRequest(BaseRequest):
    def __init__(
        self,
        image_path: str,
        upload_url: str,
        upload_headers: Optional[dict[str, str]] = None,
        **kwargs: Any
    ) -> None:
        # For S3 uploads, we'll handle this differently in the client
        super().__init__(**kwargs)
        self.image_path = image_path
        self.upload_url = upload_url
        self.upload_headers = upload_headers or {}

    def get_endpoint(self) -> str:
        return self.upload_url

    def get_method(self) -> str:
        return "PUT"


class AddMediaRequest(BaseRequest):
    def __init__(
        self,
        step_id: str,
        media_infos: list[dict[str, Any]],
        media_type: str = "image",
        **kwargs: Any
    ) -> None:
        body = {
            "step_id": step_id,
            "media_infos": media_infos,
            "type": media_type
        }
        super().__init__(body=body, **kwargs)

    def get_endpoint(self) -> str:
        return "/steps/addmedia"

    def get_method(self) -> str:
        return "POST"


class S3SignatureRequest(BaseRequest):
    def __init__(
        self,
        s3_object_name: str,
        s3_object_type: str,
        image_type: str,
        **kwargs: Any
    ) -> None:
        # This is a GET request with query parameters
        query_params = {
            "s3_object_name": s3_object_name,
            "s3_object_type": s3_object_type,
            "type": image_type
        }
        super().__init__(body=query_params, **kwargs)

    def get_endpoint(self) -> str:
        return "/sign_s3"

    def get_method(self) -> str:
        return "GET"


class SetCoverPhotoRequest(BaseRequest):
    def __init__(
        self,
        trip_id: str,
        small_thumbnail_path: str,
        large_thumbnail_path: str,
        path: str,
        media_type: int = 0,
        media_id: Optional[str] = None,
        full_res_unavailable: bool = False,
        **kwargs: Any
    ) -> None:
        self.trip_id = trip_id
        body = {
            "trip_id": trip_id,
            "small_thumbnail_path": small_thumbnail_path,
            "large_thumbnail_path": large_thumbnail_path,
            "path": path,
            "type": media_type,
            "full_res_unavailable": full_res_unavailable
        }
        if media_id:
            body["media_id"] = media_id
        
        super().__init__(body=body, **kwargs)

    def get_endpoint(self) -> str:
        return f"/trips/{self.trip_id}/cover_photo"

    def get_method(self) -> str:
        return "POST"
