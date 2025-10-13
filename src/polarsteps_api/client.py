import os
from typing import Optional, Union

import requests
from cachetools import TTLCache
from dotenv import load_dotenv

from polarsteps_api.models.base import BaseRequest, BaseResponse
from polarsteps_api.models.request import (
    GetTripRequest, GetUserByUsernameRequest,
    CreateTripRequest, UpdateTripRequest, DeleteTripRequest,
    CreateLocationRequest,
    CreateStepRequest, UpdateStepRequest, DeleteStepRequest,
    UploadImageRequest, AddMediaRequest,
    S3SignatureRequest, SetCoverPhotoRequest
)
from polarsteps_api.models.response import (
    TripResponse, UserResponse,
    CreateTripResponse, UpdateTripResponse, DeleteTripResponse,
    CreateLocationResponse,
    CreateStepResponse, UpdateStepResponse, DeleteStepResponse,
    UploadImageResponse, AddMediaResponse,
    S3SignatureResponse, SetCoverPhotoResponse
)


class HTTPClient:
    def __init__(
        self,
        base_url: str,
        remember_token: str,
    ):
        self.base_url = base_url.rstrip("/")
        self.remember_token = remember_token
        self.session = requests.Session()

        # Set default headers from config
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "polarsteps-api-version": "62",
            "Cookie": f"remember_token={remember_token}",
            "sec-ch-ua": '"Not=A?Brand";v="24", "Chromium";v="140"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"macOS"',
            "referer": "https://www.polarsteps.com/",
        }

        self.session.headers.update(headers)

    def execute(self, request: BaseRequest) -> BaseResponse:
        url = f"{self.base_url}{request.get_endpoint()}"

        # Merge request headers with session headers
        headers = {**self.session.headers, **request.headers}

        # Get request body for POST/PUT requests
        body = request.get_body()
        json_data = None
        files = None
        
        if body:
            if request.get_method() in ["POST", "PUT", "PATCH"]:
                json_data = body
            else:
                # For GET/DELETE requests, add body as query parameters
                if body:
                    import urllib.parse
                    query_params = urllib.parse.urlencode(body)
                    url = f"{url}?{query_params}"

        try:
            response = self.session.request(
                method=request.get_method(),
                url=url,
                headers=headers,
                json=json_data,
                files=files,
            )

            # Try to parse JSON, fallback to text
            try:
                data = response.json()
            except ValueError:
                data = response.text

            return BaseResponse(
                data=data,
                status_code=response.status_code,
                headers=dict(response.headers),
            )

        except requests.RequestException as e:
            # Return error response
            return BaseResponse(data={"error": str(e)}, status_code=0, headers={})


class PolarstepsClient:
    env_token: str = "POLARSTEPS_REMEMBER_TOKEN"
    base_url: str = "https://api.polarsteps.com"
    api_base_url: str = "https://www.polarsteps.com/api"

    def __init__(
        self,
        remember_token: Optional[str] = None,
        cache_ttl: int = 300,  # 5 minutes,
        cache_maxsize: int = 1_000,
    ):
        if not remember_token:
            load_dotenv()
            remember_token = os.environ.get(self.env_token)
        if not remember_token:
            raise ValueError(
                "Remember token must be provided either directly or via configuration"
            )

        self.http_client = HTTPClient(
            base_url=self.base_url,
            remember_token=remember_token,
        )
        self.api_client = HTTPClient(
            base_url=self.api_base_url,
            remember_token=remember_token,
        )
        self._cache: TTLCache[str, Union[TripResponse, UserResponse]] = TTLCache(
            maxsize=cache_maxsize, ttl=cache_ttl
        )

    def get_trip(self, trip_id: str) -> TripResponse:
        # Check the cache first
        cached_response = self._cache.get(trip_id)
        if cached_response is not None and isinstance(cached_response, TripResponse):
            return cached_response

        # Cache miss - make the API call
        request = GetTripRequest(trip_id)
        response = self.api_client.execute(request)

        trip_response = TripResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

        # Avoid caching error responses
        if trip_response.is_success:
            self._cache[trip_id] = trip_response

        return trip_response

    def get_user_by_username(self, username: str) -> UserResponse:
        # Check the cache first
        cached_response = self._cache.get(username)
        if cached_response is not None and isinstance(cached_response, UserResponse):
            return cached_response

        # Cache miss - make the API call
        request = GetUserByUsernameRequest(username)
        response = self.api_client.execute(request)

        user_response = UserResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

        # Avoid caching error responses
        if user_response.is_success:
            self._cache[username] = user_response

        return user_response

    # Write Operations - Trip Management

    def create_trip(
        self,
        name: str,
        start_date: str,
        end_date: str,
        timezone_id: str,
        summary: str = None,
        visibility: int = 0
    ) -> CreateTripResponse:
        """Create a new trip."""
        request = CreateTripRequest(
            name=name,
            start_date=start_date,
            end_date=end_date,
            timezone_id=timezone_id,
            summary=summary,
            visibility=visibility
        )
        response = self.api_client.execute(request)
        return CreateTripResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def update_trip(
        self,
        trip_id: str,
        name: str = None,
        summary: str = None,
        start_date: str = None,
        end_date: str = None,
        timezone_id: str = None,
        visibility: int = None
    ) -> UpdateTripResponse:
        """Update an existing trip."""
        request = UpdateTripRequest(
            trip_id=trip_id,
            name=name,
            summary=summary,
            start_date=start_date,
            end_date=end_date,
            timezone_id=timezone_id,
            visibility=visibility
        )
        response = self.api_client.execute(request)
        return UpdateTripResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def delete_trip(self, trip_id: str) -> DeleteTripResponse:
        """Delete a trip (use with caution - only for test trips!)."""
        request = DeleteTripRequest(trip_id=trip_id)
        response = self.api_client.execute(request)
        return DeleteTripResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    # Write Operations - Location Management

    def create_location(
        self,
        name: str,
        country_code: str,
        lat: float,
        lon: float,
        detail: str = None,
        full_detail: str = None
    ) -> CreateLocationResponse:
        """Create a new location."""
        request = CreateLocationRequest(
            name=name,
            country_code=country_code,
            lat=lat,
            lon=lon,
            detail=detail,
            full_detail=full_detail
        )
        response = self.api_client.execute(request)
        return CreateLocationResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    # Write Operations - Step Management

    def create_step(
        self,
        trip_id: str,
        location_id: str,
        name: str,
        start_time: str,
        creation_time: str,
        timezone_id: str,
        description: str = None,
        step_type: int = 1
    ) -> CreateStepResponse:
        """Create a new step."""
        request = CreateStepRequest(
            trip_id=trip_id,
            location_id=location_id,
            name=name,
            start_time=start_time,
            creation_time=creation_time,
            timezone_id=timezone_id,
            description=description,
            step_type=step_type
        )
        response = self.api_client.execute(request)
        return CreateStepResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def update_step(
        self,
        step_id: str,
        name: str = None,
        description: str = None,
        start_time: str = None,
        timezone_id: str = None
    ) -> UpdateStepResponse:
        """Update an existing step."""
        request = UpdateStepRequest(
            step_id=step_id,
            name=name,
            description=description,
            start_time=start_time,
            timezone_id=timezone_id
        )
        response = self.api_client.execute(request)
        return UpdateStepResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def delete_step(self, step_id: str) -> DeleteStepResponse:
        """Delete a step."""
        request = DeleteStepRequest(step_id=step_id)
        response = self.api_client.execute(request)
        return DeleteStepResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    # Write Operations - Media Management

    def upload_image(
        self,
        image_path: str,
        upload_url: str,
        upload_headers: dict[str, str] = None
    ) -> UploadImageResponse:
        """Upload an image to S3 (requires pre-signed URL)."""
        request = UploadImageRequest(
            image_path=image_path,
            upload_url=upload_url,
            upload_headers=upload_headers
        )
        
        # For S3 uploads, we need to handle this differently
        # This is a placeholder - the actual implementation would need
        # to read the file and upload it with the proper headers
        response = self.api_client.execute(request)
        return UploadImageResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def add_media_to_step(
        self,
        step_id: str,
        media_infos: list[dict[str, any]],
        media_type: str = "image"
    ) -> AddMediaResponse:
        """Add media to a step."""
        request = AddMediaRequest(
            step_id=step_id,
            media_infos=media_infos,
            media_type=media_type
        )
        response = self.api_client.execute(request)
        return AddMediaResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def get_s3_signature(
        self,
        s3_object_name: str,
        s3_object_type: str,
        image_type: str
    ) -> S3SignatureResponse:
        """Get S3 signature for uploading an image."""
        request = S3SignatureRequest(
            s3_object_name=s3_object_name,
            s3_object_type=s3_object_type,
            image_type=image_type
        )
        # S3 signature endpoint is on the main domain, not the API domain
        main_domain_client = HTTPClient(
            base_url="https://www.polarsteps.com",
            remember_token=self.api_client.remember_token
        )
        response = main_domain_client.execute(request)
        return S3SignatureResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    def upload_image_to_s3(
        self,
        image_path: str,
        signed_url: str,
        content_type: str = "image/jpeg"
    ) -> bool:
        """Upload an image to S3 using a signed URL."""
        try:
            with open(image_path, 'rb') as f:
                headers = {
                    'Content-Type': content_type,
                    'x-amz-acl': 'public-read',
                    'Cache-Control': 'max-age=2628000',
                    'Content-Disposition': f'attachment; filename="{os.path.basename(image_path)}"'
                }
                
                response = requests.put(signed_url, data=f, headers=headers)
                return response.status_code == 200
        except Exception as e:
            print(f"Error uploading image to S3: {e}")
            return False

    def set_trip_cover_photo(
        self,
        trip_id: str,
        small_thumbnail_path: str,
        large_thumbnail_path: str,
        path: str,
        media_type: int = 0,
        media_id: Optional[str] = None,
        full_res_unavailable: bool = False
    ) -> SetCoverPhotoResponse:
        """Set the cover photo for a trip."""
        request = SetCoverPhotoRequest(
            trip_id=trip_id,
            small_thumbnail_path=small_thumbnail_path,
            large_thumbnail_path=large_thumbnail_path,
            path=path,
            media_type=media_type,
            media_id=media_id,
            full_res_unavailable=full_res_unavailable
        )
        response = self.api_client.execute(request)
        return SetCoverPhotoResponse(
            data=response.data,
            status_code=response.status_code,
            headers=response.headers,
        )

    # Convenience Methods

    def create_step_with_images(
        self,
        trip_id: str,
        location: dict[str, any],
        step_data: dict[str, any],
        image_paths: list[str]
    ) -> CreateStepResponse:
        """
        Convenience method to create a step with images.
        This combines location creation, step creation, image upload, and media attachment.
        """
        import uuid
        from PIL import Image
        
        # First create the location
        location_response = self.create_location(
            name=location["name"],
            country_code=location["country_code"],
            lat=location["lat"],
            lon=location["lon"],
            detail=location.get("detail"),
            full_detail=location.get("full_detail")
        )
        
        if not location_response.is_success:
            raise Exception(f"Failed to create location: {location_response.data}")
        
        location_id = location_response.location_id
        
        # Create the step
        step_response = self.create_step(
            trip_id=trip_id,
            location_id=location_id,
            name=step_data["name"],
            start_time=step_data["start_time"],
            creation_time=step_data["creation_time"],
            timezone_id=step_data["timezone_id"],
            description=step_data.get("description"),
            step_type=step_data.get("step_type", 1)
        )
        
        if not step_response.is_success:
            raise Exception(f"Failed to create step: {step_response.data}")
        
        step_id = step_response.step_id
        media_infos = []
        
        # Process each image
        for i, image_path in enumerate(image_paths):
            if not os.path.exists(image_path):
                print(f"Warning: Image file not found: {image_path}")
                continue
                
            try:
                # Generate unique identifiers for this image
                image_uuid = str(uuid.uuid4())
                full_res_uuid = str(uuid.uuid4())
                large_thumb_uuid = str(uuid.uuid4())
                small_thumb_uuid = str(uuid.uuid4())
                
                # Get image dimensions
                with Image.open(image_path) as img:
                    width, height = img.size
                
                # Get S3 signatures for different image sizes
                s3_object_name = f"{image_uuid}_{full_res_uuid}"
                signature_response = self.get_s3_signature(
                    s3_object_name=s3_object_name,
                    s3_object_type="image/jpeg",
                    image_type="full_res_step_image"
                )
                
                if not signature_response.is_success:
                    print(f"Failed to get S3 signature for full res image: {signature_response.data}")
                    continue
                
                # Upload full resolution image
                upload_success = self.upload_image_to_s3(
                    image_path=image_path,
                    signed_url=signature_response.signed_url,
                    content_type="image/jpeg"
                )
                
                if not upload_success:
                    print(f"Failed to upload full res image: {image_path}")
                    continue
                
                # Get signatures for thumbnails (we'll use the same image for now)
                large_thumb_name = f"{image_uuid}_{large_thumb_uuid}"
                large_thumb_sig = self.get_s3_signature(
                    s3_object_name=large_thumb_name,
                    s3_object_type="image/jpeg",
                    image_type="large_thumb_step_image"
                )
                
                small_thumb_name = f"{image_uuid}_{small_thumb_uuid}"
                small_thumb_sig = self.get_s3_signature(
                    s3_object_name=small_thumb_name,
                    s3_object_type="image/jpeg",
                    image_type="small_thumb_step_image"
                )
                
                if not large_thumb_sig.is_success or not small_thumb_sig.is_success:
                    print(f"Failed to get thumbnail signatures for: {image_path}")
                    continue
                
                # Upload thumbnails (using same image for simplicity)
                large_upload = self.upload_image_to_s3(
                    image_path=image_path,
                    signed_url=large_thumb_sig.signed_url,
                    content_type="image/jpeg"
                )
                
                small_upload = self.upload_image_to_s3(
                    image_path=image_path,
                    signed_url=small_thumb_sig.signed_url,
                    content_type="image/jpeg"
                )
                
                if not large_upload or not small_upload:
                    print(f"Failed to upload thumbnails for: {image_path}")
                    continue
                
                # Build media info for this image
                media_info = {
                    "uuid": image_uuid,
                    "image_url": f"https://polarsteps.s3.amazonaws.com/user_images/steps/full_res/u_4939430/{s3_object_name}",
                    "big_thumbnail_url": f"https://polarsteps.s3.amazonaws.com/user_images/steps/large_thumb/u_4939430/{large_thumb_name}",
                    "small_thumbnail_url": f"https://polarsteps.s3.amazonaws.com/user_images/steps/small_thumb/u_4939430/{small_thumb_name}",
                    "full_res_width": width,
                    "full_res_height": height,
                    "order": i,
                    "full_res_unavailable": False
                }
                
                media_infos.append(media_info)
                print(f"Successfully processed image: {image_path}")
                
            except Exception as e:
                print(f"Error processing image {image_path}: {e}")
                continue
        
        # Add media to step if we have any images
        if media_infos:
            media_response = self.add_media_to_step(
                step_id=step_id,
                media_infos=media_infos,
                media_type="image"
            )
            
            if not media_response.is_success:
                print(f"Failed to add media to step: {media_response.data}")
            else:
                print(f"Successfully added {len(media_infos)} images to step")
        
        return step_response
