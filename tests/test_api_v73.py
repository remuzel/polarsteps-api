"""Payload shapes returned by the current Polarsteps API (version 73)."""

from unittest.mock import Mock

from polarsteps_api.client import API_VERSION, HTTPClient, PolarstepsClient
from polarsteps_api.models import Trip, User
from polarsteps_api.models.base import BaseResponse

STEP = {
    "id": 10,
    "uuid": "step-uuid",
    "name": "Moorea",
    "start_time": "2026-11-07T00:00:00+00:00",
    "end_time": None,
    "creation_time": "2026-11-07T10:00:00.123456+00:00",
    "location": {"id": 1, "locality": "Papeete", "country_code": "PF"},
    "user_likes": ["user-uuid"],
}
TRIP = {
    "id": 1,
    "uuid": "trip-uuid",
    "start_date": "2026-11-07T00:00:00+00:00",
    "steps": [STEP],
    "trip_buddies": [
        {"id": 5, "uuid": "b1", "status": "accepted", "buddy": {"id": 7}},
        {"id": 6, "uuid": "b2", "status": "invited", "buddy": {"id": 8}},
    ],
}


def test_version_header_is_sent():
    client = HTTPClient("https://example.com", "token")
    assert client.session.headers["Polarsteps-Api-Version"] == API_VERSION


def test_trip():
    trip = Trip(**TRIP)
    assert trip.all_steps is not None
    step = trip.all_steps[0]
    assert step.start_time == 1794009600
    assert step.location is not None and step.location.name == "Papeete"
    assert step.to_summary()["likes"] == 1
    assert trip.country_count == 1


def test_only_accepted_buddies_make_a_trip_shared():
    trip = Trip(**TRIP)
    assert [b.buddy_user_id for b in trip.trip_buddies or []] == [7]
    assert len(trip.trip_buddies_accepted_invited or []) == 2

    pending = Trip(**{**TRIP, "trip_buddies": TRIP["trip_buddies"][1:]})
    assert not pending.is_shared_trip


def test_user():
    user = User(
        id=1, uuid="u", username="jane", trips=[TRIP], stats={"country_count": 40}
    )
    assert user.alltrips is not None and user.alltrips[0].id == 1
    assert user.to_profile()["country_count"] == 40
    assert user.to_profile()["trip_count"] == 1


def test_step_timestamp_uses_step_timezone():
    trip = Trip(**{**TRIP, "steps": [{**STEP, "timezone_id": "Pacific/Tahiti"}]})
    assert trip.all_steps is not None
    assert trip.all_steps[0].timestamp == "2026/11/06 14:00:00"


def test_unparsable_responses_are_not_cached():
    client = PolarstepsClient(remember_token="token")
    client.http_client.execute = Mock(
        side_effect=[BaseResponse({"bad": 1}, 200, {}), BaseResponse(TRIP, 200, {})]
    )
    assert client.get_trip("1").trip is None
    assert client.get_trip("1").trip is not None
    assert client.get_trip("1").trip is not None  # cached
    assert client.http_client.execute.call_count == 2
