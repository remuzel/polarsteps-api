import os
from typing import Optional, TypeVar, Union

import requests
from cachetools import TTLCache
from dotenv import load_dotenv

from polarsteps_api.models.base import BaseRequest, BaseResponse
from polarsteps_api.models.request import GetTripRequest, GetUserByUsernameRequest
from polarsteps_api.models.response import TripResponse, UserResponse

# Every endpoint 404s without a supported version. This is the one polarsteps.com uses.
API_VERSION = "73"

REQUEST_TIMEOUT_SECONDS = 30

ResponseT = TypeVar("ResponseT", TripResponse, UserResponse)


class HTTPClient:
    def __init__(
        self,
        base_url: str,
        remember_token: str,
        api_version: str = API_VERSION,
    ):
        self.base_url = base_url.rstrip("/")
        self.remember_token = remember_token
        self.session = requests.Session()

        # Set default headers from config
        headers = {
            "User-Agent": "PolarstepsClient/1.0",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Polarsteps-Api-Version": api_version,
            "Cookie": f"remember_token={remember_token}",
        }

        self.session.headers.update(headers)

    def execute(self, request: BaseRequest) -> BaseResponse:
        url = f"{self.base_url}{request.get_endpoint()}"

        # Merge request headers with session headers
        headers = {**self.session.headers, **request.headers}

        try:
            response = self.session.request(
                method=request.get_method(),
                url=url,
                headers=headers,
                timeout=REQUEST_TIMEOUT_SECONDS,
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
        self._cache: TTLCache[str, Union[TripResponse, UserResponse]] = TTLCache(
            maxsize=cache_maxsize, ttl=cache_ttl
        )

    def get_trip(self, trip_id: str) -> TripResponse:
        return self._get(f"trip:{trip_id}", GetTripRequest(trip_id), TripResponse)

    def get_user_by_username(self, username: str) -> UserResponse:
        return self._get(
            f"user:{username}", GetUserByUsernameRequest(username), UserResponse
        )

    def _get(
        self, cache_key: str, request: BaseRequest, response_type: type[ResponseT]
    ) -> ResponseT:
        cached_response = self._cache.get(cache_key)
        if isinstance(cached_response, response_type):
            return cached_response

        raw = self.http_client.execute(request)
        response = response_type(
            data=raw.data, status_code=raw.status_code, headers=raw.headers
        )

        # Avoid caching responses which failed or could not be parsed
        if response.is_success and response.is_parsed:
            self._cache[cache_key] = response

        return response
