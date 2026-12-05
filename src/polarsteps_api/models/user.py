from statistics import median
from typing import TYPE_CHECKING, Any, Optional, Union

from pydantic import AliasChoices, BaseModel, Field, field_validator, model_validator

from polarsteps_api.models.base import parse_timestamp

if TYPE_CHECKING:
    from polarsteps_api.models.trip import Location, Trip

# Thresholds for User.is_popular
POPULAR_FOLLOWERS = 100
POPULAR_FOLLOW_RATIO = 2
POPULAR_MEDIAN_TRIP_VIEWS = 500
POPULAR_LIKES_PER_STEP = 10


class Stats(BaseModel):
    continents: list[str] = []
    country_codes: list[str] = []
    country_count: int = 0
    furthest_place_from_home_country: Optional[str] = None
    furthest_place_from_home_km: Optional[int] = None
    furthest_place_from_home_location: Optional[str] = None
    km_count: Optional[Union[str, float]] = None
    last_trip_end_date: Optional[float] = None
    like_count: Optional[int] = None
    step_count: Optional[int] = None
    time_traveled_in_seconds: Optional[int] = None
    trip_count: Optional[int] = None
    world_percentage: Optional[float] = None

    @field_validator("last_trip_end_date", mode="before")
    @classmethod
    def validate_timestamps(cls, v: Any) -> Any:
        """Validate timestamp fields."""
        return parse_timestamp(v)


class User(BaseModel):
    id: int
    uuid: str
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    description: Optional[str] = None
    profile_image_path: Optional[str] = None
    profile_image_thumb_path: Optional[str] = None
    living_location: Optional["Location"] = None
    living_location_id: Optional[int] = None
    living_location_name: Optional[str] = None
    locale: Optional[str] = None
    visibility: Optional[int] = None
    creation_date: Optional[float] = None
    temperature_is_celsius: Optional[bool] = True
    unit_is_km: Optional[bool] = True
    country_count: Optional[int] = 0
    country_count_public: Optional[int] = 0
    country_count_followers: Optional[int] = 0
    has_multiple_devices: Optional[bool] = False
    fb_id: Optional[str] = None
    google_id: Optional[str] = None
    last_modified: Optional[float] = None
    synchronized: Optional[bool] = None
    mashup: Optional[Union[bool, dict[str, Any]]] = None
    mashup_user_id: Optional[int] = None
    traveller_type: Optional[str] = None
    currency: Optional[str] = None
    saved_spots: Optional[list[dict[str, Any]]] = []
    stats: Optional["Stats"] = None
    follower_count: Optional[int] = None
    followee_count: Optional[int] = None
    followers: Optional[list["User"]] = []
    followees: Optional[list["User"]] = []
    follow_requests: Optional[list["User"]] = []
    sent_follow_requests: Optional[list["User"]] = []
    alltrips: Optional[list["Trip"]] = Field(
        default=[], validation_alias=AliasChoices("alltrips", "trips")
    )

    @field_validator("creation_date", "last_modified", mode="before")
    @classmethod
    def validate_timestamps(cls, v: Any) -> Any:
        """Validate timestamp fields."""
        return parse_timestamp(v)

    @model_validator(mode="after")
    def default_country_count(self) -> "User":
        """The country count is now only exposed through the stats"""
        if not self.country_count and self.stats:
            self.country_count = self.stats.country_count
        return self

    @property
    def n_followers(self) -> int:
        if self.follower_count is not None:
            return self.follower_count
        return len(self.followers or [])

    @property
    def n_followees(self) -> int:
        if self.followee_count is not None:
            return self.followee_count
        return len(self.followees or [])

    @property
    def is_popular(self) -> bool:
        """Whether at least two of these hold, as each is easily skewed on its own:

        - audience: they have many followers
        - influence: far more people follow them than they follow
        - engagement: their trips are typically viewed a lot, or their steps liked
        """
        views = [trip.views or 0 for trip in self.alltrips or [] if not trip.is_deleted]
        likes = (self.stats and self.stats.like_count) or 0
        steps = (self.stats and self.stats.step_count) or 0

        has_audience = self.n_followers >= POPULAR_FOLLOWERS
        has_influence = (
            self.n_followers > 0
            and self.n_followers >= POPULAR_FOLLOW_RATIO * self.n_followees
        )
        has_engagement = (
            bool(views) and median(views) >= POPULAR_MEDIAN_TRIP_VIEWS
        ) or (steps > 0 and likes / steps >= POPULAR_LIKES_PER_STEP)

        return sum((has_audience, has_influence, has_engagement)) >= 2

    def to_profile(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "description": self.description,
            "profile_image_path": self.profile_image_path,
            "country_count": self.country_count,
            "trip_count": len(self.alltrips or []),
            "living_location": self.living_location.model_dump(
                exclude={"uuid", "precision"}
            )
            if self.living_location
            else "Unknown",
            "is_popular": self.is_popular,
        }

    def to_social(self) -> dict:
        return {
            "followers": [follower.username for follower in (self.followers or [])],
            "followers_count": self.n_followers,
            "followees": [followee.username for followee in (self.followees or [])],
            "followees_count": self.n_followees,
            "is_popular": self.is_popular,
        }

    def to_summary(self) -> dict:
        """Return a compact summary of the user"""
        return {
            "id": self.id,
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "description": self.description,
            "profile_image_path": self.profile_image_path,
            "living_location": self.living_location.model_dump(
                exclude={"uuid", "precision"}
            )
            if self.living_location
            else "Unknown",
            "country_count": self.country_count,
            "trip_count": len(self.alltrips or []),
            "followers": [follower.username for follower in (self.followers or [])],
            "followers_count": self.n_followers,
            "followees": [followee.username for followee in (self.followees or [])],
            "followees_count": self.n_followees,
            "is_popular": self.is_popular,
            "stats": self.stats.model_dump() if self.stats else "Unknown",
        }

    def to_trips_summary(self) -> dict:
        """Return user info with trip summaries only"""
        summary = self.to_summary()
        summary["trips"] = [
            trip.to_summary() for trip in (self.alltrips or []) if not trip.is_deleted
        ]
        return summary
