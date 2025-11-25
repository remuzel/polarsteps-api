"""Fixtures for testing Polarsteps API schema compatibility.

This module provides test fixtures that represent both legacy and modern
Polarsteps API response formats, allowing comprehensive testing of data type
normalization and backward compatibility.

Legacy formats:
- fb_publish_status: Returns as integer (0, 1, 2)
- featured_priority_for_new_users: Returns as boolean (True/False)

Modern formats:
- fb_publish_status: Returns as string ("unpublished", "published", etc.)
- featured_priority_for_new_users: Returns as integer or null
"""

from polarsteps_api.models.trip import Step, Trip, Location, MediaItem, CoverPhoto


# ============================================================================
# STEP FIXTURES
# ============================================================================

def create_legacy_step(**kwargs) -> Step:
    """Create a Step fixture with legacy fb_publish_status (integer format).

    Legacy API returns fb_publish_status as integer:
    - 0 = unpublished
    - 1 = published
    - 2 = scheduled
    """
    defaults = {
        "id": 1,
        "uuid": "step-legacy-001",
        "trip_id": 100,
        "name": "Legacy Step",
        "fb_publish_status": 1,  # Legacy format: integer
    }
    defaults.update(kwargs)
    return Step(**defaults)


def create_modern_step(**kwargs) -> Step:
    """Create a Step fixture with modern fb_publish_status (string format).

    Modern API returns fb_publish_status as string:
    - "unpublished"
    - "published"
    - "scheduled"
    - None
    """
    defaults = {
        "id": 2,
        "uuid": "step-modern-001",
        "trip_id": 100,
        "name": "Modern Step",
        "fb_publish_status": "published",  # Modern format: string
    }
    defaults.update(kwargs)
    return Step(**defaults)


def create_step_with_null_fb_publish(**kwargs) -> Step:
    """Create a Step fixture with null fb_publish_status."""
    defaults = {
        "id": 3,
        "uuid": "step-null-fb-001",
        "trip_id": 100,
        "name": "Step with Null FB Status",
        "fb_publish_status": None,
    }
    defaults.update(kwargs)
    return Step(**defaults)


def create_step_with_all_fields(**kwargs) -> Step:
    """Create a fully-featured Step fixture with all optional fields populated."""
    defaults = {
        "id": 10,
        "uuid": "step-complete-001",
        "trip_id": 100,
        "location": Location(
            id=1,
            uuid="loc-001",
            name="Test Location",
            lat=48.8566,
            lon=2.3522,
            country="France",
            country_code="FR",
        ),
        "start_time": 1640995200.0,  # 2022-01-01 UTC
        "end_time": 1641081600.0,    # 2022-01-02 UTC
        "name": "Complete Step",
        "display_name": "A Complete Test Step",
        "slug": "complete-step",
        "display_slug": "a-complete-test-step",
        "description": "This is a complete step with all fields populated",
        "creation_time": 1640908800.0,
        "type": 1,
        "supertype": "visit",
        "timezone_id": "Europe/Paris",
        "weather_condition": "Sunny",
        "weather_temperature": 22.5,
        "views": 150,
        "comment_count": 5,
        "location_id": 1,
        "is_deleted": False,
        "fb_publish_status": "published",
        "open_graph_id": "og-001",
        "main_media_item_path": "/media/step-10/main.jpg",
        "media": [
            MediaItem(
                id=1,
                uuid="media-001",
                type=1,
                path="/path/to/image.jpg",
                step_id=10,
            ),
            MediaItem(
                id=2,
                uuid="media-002",
                type=1,
                path="/path/to/image2.jpg",
                step_id=10,
            ),
        ],
        "user_likes": [{"id": 1, "user_id": 999}],
    }
    defaults.update(kwargs)
    return Step(**defaults)


# ============================================================================
# TRIP FIXTURES
# ============================================================================

def create_legacy_trip(**kwargs) -> Trip:
    """Create a Trip fixture with legacy field formats.

    Legacy API returns:
    - fb_publish_status: integer (0, 1, 2)
    - featured_priority_for_new_users: boolean (True/False)
    """
    defaults = {
        "id": 100,
        "uuid": "trip-legacy-001",
        "name": "Legacy Trip",
        "fb_publish_status": 0,  # Legacy format: integer
        "featured_priority_for_new_users": True,  # Legacy format: boolean
    }
    defaults.update(kwargs)
    return Trip(**defaults)


def create_modern_trip(**kwargs) -> Trip:
    """Create a Trip fixture with modern field formats.

    Modern API returns:
    - fb_publish_status: string ("unpublished", "published", etc.) or None
    - featured_priority_for_new_users: integer or None
    """
    defaults = {
        "id": 101,
        "uuid": "trip-modern-001",
        "name": "Modern Trip",
        "fb_publish_status": "unpublished",  # Modern format: string
        "featured_priority_for_new_users": 3,  # Modern format: integer
    }
    defaults.update(kwargs)
    return Trip(**defaults)


def create_trip_with_null_fields(**kwargs) -> Trip:
    """Create a Trip fixture with null values for schema compatibility fields."""
    defaults = {
        "id": 102,
        "uuid": "trip-null-001",
        "name": "Trip with Null Fields",
        "fb_publish_status": None,
        "featured_priority_for_new_users": None,
    }
    defaults.update(kwargs)
    return Trip(**defaults)


def create_trip_with_all_fields(**kwargs) -> Trip:
    """Create a fully-featured Trip fixture with all optional fields populated.

    This fixture represents a complete trip as returned by the Polarsteps API.
    """
    cover_photo = CoverPhoto(
        id=1,
        uuid="cover-photo-001",
        path="/cover/image.jpg",
        small_thumbnail_path="/cover/thumb-small.jpg",
        large_thumbnail_path="/cover/thumb-large.jpg",
        type=1,
        full_res_unavailable=False,
        trip_id=200,
    )

    steps = [
        Step(
            id=i,
            uuid=f"step-{i}",
            trip_id=200,
            name=f"Step {i}",
            description=f"Description for step {i}",
            start_time=1640995200.0 + (i * 86400),  # Each step 1 day apart
            location=Location(
                name=f"Location {i}",
                country=f"Country {i}",
                country_code=f"C{i}",
            ),
        )
        for i in range(1, 6)  # Create 5 steps
    ]

    defaults = {
        "id": 200,
        "uuid": "trip-complete-001",
        "name": "Complete Trip",
        "display_name": "A Complete Test Trip",
        "slug": "complete-trip",
        "display_slug": "a-complete-test-trip",
        "summary": "This is a complete trip with all fields populated",
        "start_date": 1640995200.0,  # 2022-01-01 UTC
        "end_date": 1641600000.0,    # 2022-01-08 UTC
        "creation_time": 1640908800.0,
        "last_modified": 1641686400.0,
        "total_km": 1234.5,
        "step_count": 5,
        "views": 500,
        "visibility": 1,
        "timezone_id": "UTC",
        "cover_photo": cover_photo,
        "cover_photo_path": "/cover/image.jpg",
        "cover_photo_thumb_path": "/cover/thumb.jpg",
        "user_id": 999,
        "all_steps": steps,
        "is_deleted": False,
        "language": "en",
        "type": 1,
        "fb_publish_status": "published",
        "feature_date": 1641081600.0,
        "feature_text": "Featured Trip",
        "featured": True,
        "featured_priority_for_new_users": 5,
        "future_timeline_last_modified": 1641686400.0,
        "open_graph_id": "og-trip-200",
        "planned_steps_visible": True,
        "synchronized": True,
        "country_count": 3,
        "like_count": 25,
        "quality_score": 0.95,
        "has_ordered_travel_book": False,
        "meta_data": {"custom_field": "custom_value"},
    }
    defaults.update(kwargs)
    return Trip(**defaults)


def create_trip_with_legacy_featured_priority(**kwargs) -> Trip:
    """Create a Trip with legacy featured_priority_for_new_users (boolean)."""
    defaults = {
        "id": 103,
        "uuid": "trip-legacy-featured-001",
        "name": "Trip with Legacy Featured Priority",
        "featured_priority_for_new_users": True,  # Legacy format: boolean
    }
    defaults.update(kwargs)
    return Trip(**defaults)


def create_trip_with_modern_featured_priority(**kwargs) -> Trip:
    """Create a Trip with modern featured_priority_for_new_users (integer)."""
    defaults = {
        "id": 104,
        "uuid": "trip-modern-featured-001",
        "name": "Trip with Modern Featured Priority",
        "featured_priority_for_new_users": 7,  # Modern format: integer
    }
    defaults.update(kwargs)
    return Trip(**defaults)


# ============================================================================
# MIXED FORMAT FIXTURES
# ============================================================================

def create_trip_mixed_legacy_modern(**kwargs) -> Trip:
    """Create a Trip with mixed legacy/modern formats (edge case testing).

    Some fields in legacy format, others in modern format.
    This helps test robustness of normalization logic.
    """
    defaults = {
        "id": 105,
        "uuid": "trip-mixed-001",
        "name": "Mixed Format Trip",
        "fb_publish_status": 1,  # Legacy: integer
        "featured_priority_for_new_users": 4,  # Modern: integer
    }
    defaults.update(kwargs)
    return Trip(**defaults)


def create_step_with_empty_location(**kwargs) -> Step:
    """Create a Step with an empty location object."""
    defaults = {
        "id": 11,
        "uuid": "step-empty-location-001",
        "trip_id": 100,
        "name": "Step with Empty Location",
        "location": Location(),  # Empty location
        "fb_publish_status": "published",
    }
    defaults.update(kwargs)
    return Step(**defaults)


def create_step_with_empty_media(**kwargs) -> Step:
    """Create a Step with empty media list."""
    defaults = {
        "id": 12,
        "uuid": "step-empty-media-001",
        "trip_id": 100,
        "name": "Step with Empty Media",
        "media": [],
        "fb_publish_status": 0,  # Legacy format
    }
    defaults.update(kwargs)
    return Step(**defaults)
