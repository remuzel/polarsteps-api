"""Comprehensive tests for Polarsteps API schema compatibility.

This test suite verifies that the API client correctly handles different data
types for certain fields based on account age (legacy vs. modern formats):

- fb_publish_status: Legacy returns int (0,1,2), modern returns strings or null
- featured_priority_for_new_users: Legacy returns bool, modern returns int or null

The tests ensure backward compatibility and proper normalization of these fields
across both Step and Trip models.
"""

import pytest
from polarsteps_api.models.trip import Step, Trip
from tests.fixtures.legacy_data import (
    create_legacy_step,
    create_modern_step,
    create_step_with_null_fb_publish,
    create_step_with_all_fields,
    create_step_with_empty_location,
    create_step_with_empty_media,
    create_legacy_trip,
    create_modern_trip,
    create_trip_with_null_fields,
    create_trip_with_all_fields,
    create_trip_with_legacy_featured_priority,
    create_trip_with_modern_featured_priority,
    create_trip_mixed_legacy_modern,
)


class TestFbPublishStatusCompatibility:
    """Test fb_publish_status field compatibility across Step and Trip models.

    The Polarsteps API returns fb_publish_status in different formats:
    - Legacy: integer (0, 1, 2)
    - Modern: string ("unpublished", "published", etc.) or None

    These tests ensure the models accept both formats. The validators normalize
    integers to strings according to the mapping:
    - 0 → "unpublished"
    - 1 → "published"
    - 2 → "pending"
    """

    # ========================================================================
    # STEP: fb_publish_status TESTS
    # ========================================================================

    def test_step_accepts_legacy_fb_publish_status_integer(self):
        """Test that Step accepts fb_publish_status as integer (legacy format)."""
        step = create_legacy_step(fb_publish_status=1)

        # Validator normalizes integer 1 to string "published"
        assert step.fb_publish_status == "published"
        assert isinstance(step.fb_publish_status, str)

    def test_step_accepts_legacy_fb_publish_status_zero(self):
        """Test that Step accepts fb_publish_status=0 (unpublished)."""
        step = create_legacy_step(fb_publish_status=0)

        # Validator normalizes integer 0 to string "unpublished"
        assert step.fb_publish_status == "unpublished"
        assert isinstance(step.fb_publish_status, str)

    def test_step_accepts_legacy_fb_publish_status_two(self):
        """Test that Step accepts fb_publish_status=2 (pending)."""
        step = create_legacy_step(fb_publish_status=2)

        # Validator normalizes integer 2 to string "pending"
        assert step.fb_publish_status == "pending"
        assert isinstance(step.fb_publish_status, str)

    def test_step_accepts_modern_fb_publish_status_string(self):
        """Test that Step accepts fb_publish_status as string (modern format)."""
        step = create_modern_step(fb_publish_status="published")

        assert step.fb_publish_status == "published"
        assert isinstance(step.fb_publish_status, str)

    def test_step_accepts_modern_fb_publish_status_unpublished(self):
        """Test that Step accepts fb_publish_status='unpublished'."""
        step = create_modern_step(fb_publish_status="unpublished")

        assert step.fb_publish_status == "unpublished"
        assert isinstance(step.fb_publish_status, str)

    def test_step_accepts_modern_fb_publish_status_scheduled(self):
        """Test that Step accepts fb_publish_status='scheduled'."""
        step = create_modern_step(fb_publish_status="scheduled")

        assert step.fb_publish_status == "scheduled"
        assert isinstance(step.fb_publish_status, str)

    def test_step_accepts_null_fb_publish_status(self):
        """Test that Step accepts None for fb_publish_status."""
        step = create_step_with_null_fb_publish()

        assert step.fb_publish_status is None

    def test_step_fb_publish_status_defaults_to_none(self):
        """Test that fb_publish_status defaults to None when not provided."""
        step = Step(id=1, uuid="test-step", trip_id=1)

        assert step.fb_publish_status is None

    def test_step_all_legacy_values_stored_correctly(self):
        """Test that all legacy fb_publish_status values are normalized correctly."""
        legacy_mapping = {0: "unpublished", 1: "published", 2: "pending"}

        for value, expected in legacy_mapping.items():
            step = create_legacy_step(fb_publish_status=value)
            assert step.fb_publish_status == expected

    def test_step_various_modern_string_values(self):
        """Test Step with various modern string formats."""
        modern_values = ["published", "unpublished", "scheduled"]

        for value in modern_values:
            step = create_modern_step(fb_publish_status=value)
            assert step.fb_publish_status == value

    # ========================================================================
    # TRIP: fb_publish_status TESTS
    # ========================================================================

    def test_trip_accepts_legacy_fb_publish_status_integer(self):
        """Test that Trip accepts fb_publish_status as integer (legacy format)."""
        trip = create_legacy_trip(fb_publish_status=0)

        # Validator normalizes integer 0 to string "unpublished"
        assert trip.fb_publish_status == "unpublished"
        assert isinstance(trip.fb_publish_status, str)

    def test_trip_accepts_legacy_fb_publish_status_one(self):
        """Test that Trip accepts fb_publish_status=1 (published)."""
        trip = create_legacy_trip(fb_publish_status=1)

        # Validator normalizes integer 1 to string "published"
        assert trip.fb_publish_status == "published"
        assert isinstance(trip.fb_publish_status, str)

    def test_trip_accepts_legacy_fb_publish_status_two(self):
        """Test that Trip accepts fb_publish_status=2 (pending)."""
        trip = create_legacy_trip(fb_publish_status=2)

        # Validator normalizes integer 2 to string "pending"
        assert trip.fb_publish_status == "pending"
        assert isinstance(trip.fb_publish_status, str)

    def test_trip_accepts_modern_fb_publish_status_string(self):
        """Test that Trip accepts fb_publish_status as string (modern format)."""
        trip = create_modern_trip(fb_publish_status="published")

        assert trip.fb_publish_status == "published"
        assert isinstance(trip.fb_publish_status, str)

    def test_trip_accepts_modern_fb_publish_status_unpublished(self):
        """Test that Trip accepts fb_publish_status='unpublished'."""
        trip = create_modern_trip(fb_publish_status="unpublished")

        assert trip.fb_publish_status == "unpublished"

    def test_trip_accepts_null_fb_publish_status(self):
        """Test that Trip accepts None for fb_publish_status."""
        trip = create_trip_with_null_fields()

        assert trip.fb_publish_status is None

    def test_trip_fb_publish_status_defaults_to_none(self):
        """Test that fb_publish_status defaults to None when not provided."""
        trip = Trip(id=1, uuid="test-trip")

        assert trip.fb_publish_status is None

    def test_trip_all_legacy_values_stored_correctly(self):
        """Test that all legacy fb_publish_status values are normalized correctly."""
        legacy_mapping = {0: "unpublished", 1: "published", 2: "pending"}

        for value, expected in legacy_mapping.items():
            trip = create_legacy_trip(fb_publish_status=value)
            assert trip.fb_publish_status == expected

    def test_trip_various_modern_string_values(self):
        """Test Trip with various modern string formats."""
        modern_values = ["published", "unpublished", "scheduled"]

        for value in modern_values:
            trip = create_modern_trip(fb_publish_status=value)
            assert trip.fb_publish_status == value

    # ========================================================================
    # CROSS-MODEL CONSISTENCY TESTS
    # ========================================================================

    def test_step_and_trip_handle_same_legacy_format(self):
        """Test that Step and Trip handle legacy format consistently."""
        step = create_legacy_step(fb_publish_status=1)
        trip = create_legacy_trip(fb_publish_status=1)

        # Both should normalize integer 1 to string "published"
        assert step.fb_publish_status == trip.fb_publish_status
        assert isinstance(step.fb_publish_status, str)
        assert isinstance(trip.fb_publish_status, str)
        assert step.fb_publish_status == "published"

    def test_step_and_trip_handle_same_modern_format(self):
        """Test that Step and Trip handle modern format consistently."""
        step = create_modern_step(fb_publish_status="published")
        trip = create_modern_trip(fb_publish_status="published")

        assert step.fb_publish_status == trip.fb_publish_status
        assert isinstance(step.fb_publish_status, str)
        assert isinstance(trip.fb_publish_status, str)


class TestFeaturedPriorityCompatibility:
    """Test featured_priority_for_new_users field compatibility.

    The Polarsteps API returns featured_priority_for_new_users in different formats:
    - Legacy: boolean (True/False)
    - Modern: integer or None

    Validators normalize these values:
    - True → 1
    - False → None
    - integers 1-10 → kept as is
    - integers outside 1-10 → None

    Note: The Step model does not have this field, only Trip does.
    These tests verify Trip's handling of both formats.
    """

    def test_trip_accepts_legacy_featured_priority_true(self):
        """Test that Trip accepts featured_priority_for_new_users=True (legacy)."""
        trip = create_trip_with_legacy_featured_priority(
            featured_priority_for_new_users=True
        )

        # Validator normalizes True to 1
        assert trip.featured_priority_for_new_users == 1
        assert isinstance(trip.featured_priority_for_new_users, int)

    def test_trip_accepts_legacy_featured_priority_false(self):
        """Test that Trip accepts featured_priority_for_new_users=False (legacy)."""
        trip = create_trip_with_legacy_featured_priority(
            featured_priority_for_new_users=False
        )

        # Validator normalizes False to None
        assert trip.featured_priority_for_new_users is None

    def test_trip_accepts_modern_featured_priority_integer(self):
        """Test that Trip accepts featured_priority_for_new_users as integer (1-10)."""
        trip = create_trip_with_modern_featured_priority(
            featured_priority_for_new_users=3
        )

        # Valid range 1-10 is kept as is
        assert trip.featured_priority_for_new_users == 3
        assert isinstance(trip.featured_priority_for_new_users, int)

    def test_trip_accepts_modern_featured_priority_zero(self):
        """Test that Trip accepts featured_priority_for_new_users=0."""
        trip = create_modern_trip(featured_priority_for_new_users=0)

        # Validator filters out 0 (outside 1-10 range) to None
        assert trip.featured_priority_for_new_users is None

    def test_trip_accepts_modern_featured_priority_large_integer(self):
        """Test that Trip filters out featured_priority_for_new_users with large values."""
        trip = create_modern_trip(featured_priority_for_new_users=999)

        # Validator filters out values outside 1-10 to None
        assert trip.featured_priority_for_new_users is None

    def test_trip_accepts_null_featured_priority(self):
        """Test that Trip accepts None for featured_priority_for_new_users."""
        trip = create_trip_with_null_fields()

        assert trip.featured_priority_for_new_users is None

    def test_trip_featured_priority_defaults_to_none(self):
        """Test that featured_priority_for_new_users defaults to None."""
        trip = Trip(id=1, uuid="test-trip")

        assert trip.featured_priority_for_new_users is None

    def test_trip_various_modern_integer_values(self):
        """Test Trip with various modern integer values."""
        test_cases = [
            (0, None),      # Outside valid range, normalized to None
            (1, 1),         # Valid range, kept as is
            (5, 5),         # Valid range, kept as is
            (10, 10),       # Valid range, kept as is
            (100, None),    # Outside valid range, normalized to None
        ]

        for value, expected in test_cases:
            trip = create_modern_trip(featured_priority_for_new_users=value)
            assert trip.featured_priority_for_new_users == expected

    def test_trip_legacy_and_modern_values_normalized_consistently(self):
        """Test that both legacy and modern formats normalize appropriately."""
        # Legacy format: True → 1
        legacy_trip = Trip(
            id=1,
            uuid="test-1",
            featured_priority_for_new_users=True,
        )
        # Modern format: 1 → 1
        modern_trip = Trip(
            id=2,
            uuid="test-2",
            featured_priority_for_new_users=1,
        )

        # Both should normalize to 1
        assert legacy_trip.featured_priority_for_new_users == 1
        assert modern_trip.featured_priority_for_new_users == 1


class TestMixedFormatScenarios:
    """Test real-world scenarios where mixed formats might occur.

    These tests simulate edge cases and mixed-format responses that might
    come from the Polarsteps API in transition periods or with account variations.
    """

    def test_trip_with_mixed_legacy_modern_formats(self):
        """Test Trip with both legacy and modern formats in same object."""
        trip = create_trip_mixed_legacy_modern(
            fb_publish_status=1,  # Legacy: integer
            featured_priority_for_new_users=4,  # Modern: integer
        )

        # fb_publish_status: integer 1 normalizes to "published"
        assert trip.fb_publish_status == "published"
        assert isinstance(trip.fb_publish_status, str)
        # featured_priority_for_new_users: integer 4 (valid 1-10) is kept
        assert trip.featured_priority_for_new_users == 4
        assert isinstance(trip.featured_priority_for_new_users, int)

    def test_step_with_various_legacy_formats(self):
        """Test Step with multiple legacy format values."""
        legacy_mapping = {0: "unpublished", 1: "published", 2: "pending"}

        for legacy_value, expected in legacy_mapping.items():
            step = Step(
                id=1,
                uuid="test",
                trip_id=1,
                fb_publish_status=legacy_value,
            )
            # Integers normalize to strings
            assert step.fb_publish_status == expected

    def test_trip_with_complete_legacy_data(self):
        """Test Trip with complete legacy format data."""
        trip = Trip(
            id=100,
            uuid="legacy-trip",
            name="Legacy Trip",
            fb_publish_status=0,  # Legacy format
            featured_priority_for_new_users=True,  # Legacy format
            start_date=1640995200.0,
            end_date=1641081600.0,
        )

        # Integer 0 normalizes to "unpublished"
        assert trip.fb_publish_status == "unpublished"
        # Boolean True normalizes to 1
        assert trip.featured_priority_for_new_users == 1

    def test_trip_with_complete_modern_data(self):
        """Test Trip with complete modern format data."""
        trip = Trip(
            id=101,
            uuid="modern-trip",
            name="Modern Trip",
            fb_publish_status="published",  # Modern format
            featured_priority_for_new_users=5,  # Modern format
            start_date=1640995200.0,
            end_date=1641081600.0,
        )

        assert trip.fb_publish_status == "published"
        assert trip.featured_priority_for_new_users == 5

    def test_step_with_all_fields_uses_modern_format(self):
        """Test fully-featured Step with modern format."""
        step = create_step_with_all_fields()

        assert step.fb_publish_status == "published"
        assert isinstance(step.fb_publish_status, str)
        assert step.id == 10
        assert step.location is not None
        assert step.location.name == "Test Location"

    def test_trip_with_all_fields_uses_modern_format(self):
        """Test fully-featured Trip with modern format."""
        trip = create_trip_with_all_fields()

        assert trip.fb_publish_status == "published"
        assert isinstance(trip.fb_publish_status, str)
        assert trip.featured_priority_for_new_users == 5
        assert isinstance(trip.featured_priority_for_new_users, int)
        assert len(trip.all_steps or []) == 5

    def test_step_with_empty_location_and_legacy_fb_status(self):
        """Test Step with empty location and legacy fb_publish_status."""
        step = create_step_with_empty_location(fb_publish_status=0)

        # Integer 0 normalizes to "unpublished"
        assert step.fb_publish_status == "unpublished"
        assert step.location is not None  # Empty but not None

    def test_step_with_empty_media_and_legacy_fb_status(self):
        """Test Step with empty media and legacy fb_publish_status."""
        step = create_step_with_empty_media(fb_publish_status=1)

        # Integer 1 normalizes to "published"
        assert step.fb_publish_status == "published"
        assert step.media == []


class TestFieldNormalizationEdgeCases:
    """Test edge cases and boundary conditions for field normalization.

    These tests ensure robustness when handling unusual or boundary values
    that might appear in the Polarsteps API responses.
    """

    def test_step_fb_publish_status_string_preservation(self):
        """Test that string values are preserved exactly as provided."""
        custom_string = "custom_status_value"
        step = Step(id=1, uuid="test", trip_id=1, fb_publish_status=custom_string)

        # String values are passed through the validator unchanged
        assert step.fb_publish_status == custom_string

    def test_trip_featured_priority_negative_integer(self):
        """Test Trip with negative featured_priority_for_new_users value."""
        trip = Trip(
            id=1,
            uuid="test",
            featured_priority_for_new_users=-1,
        )

        # Negative integers are outside valid range (1-10), so normalized to None
        assert trip.featured_priority_for_new_users is None

    def test_trip_featured_priority_very_large_integer(self):
        """Test Trip filters out very large featured_priority_for_new_users value."""
        large_value = 999999
        trip = Trip(
            id=1,
            uuid="test",
            featured_priority_for_new_users=large_value,
        )

        # Values outside valid range (1-10) are normalized to None
        assert trip.featured_priority_for_new_users is None

    def test_multiple_steps_with_mixed_formats(self):
        """Test creating multiple steps with different format combinations."""
        legacy_mapping = {0: "unpublished", 1: "published", 2: "pending"}
        steps = [
            create_legacy_step(id=i, uuid=f"step-{i}", fb_publish_status=i % 3)
            for i in range(1, 6)
        ]

        assert len(steps) == 5
        assert steps[0].fb_publish_status == legacy_mapping[1]  # "published"
        assert steps[1].fb_publish_status == legacy_mapping[2]  # "pending"
        assert steps[2].fb_publish_status == legacy_mapping[0]  # "unpublished"
        assert steps[3].fb_publish_status == legacy_mapping[1]  # "published"
        assert steps[4].fb_publish_status == legacy_mapping[2]  # "pending"

    def test_trip_model_dump_returns_normalized_values(self):
        """Test that model_dump returns normalized field values."""
        trip = Trip(
            id=1,
            uuid="test",
            name="Test Trip",
            fb_publish_status=1,
            featured_priority_for_new_users=True,
        )

        dumped = trip.model_dump()

        # Values are normalized in the model, so dump shows normalized values
        assert dumped["fb_publish_status"] == "published"
        assert dumped["featured_priority_for_new_users"] == 1

    def test_step_model_dump_returns_normalized_values(self):
        """Test that Step model_dump returns normalized field values."""
        step = Step(
            id=1,
            uuid="test",
            trip_id=1,
            fb_publish_status=2,  # Legacy integer format
        )

        dumped = step.model_dump()

        # Value is normalized by validator, dump shows normalized value
        assert dumped["fb_publish_status"] == "pending"


class TestBatchOperations:
    """Test handling of multiple Steps/Trips with format variations.

    These tests simulate real-world scenarios where an API response
    contains multiple objects with different format variations.
    """

    def test_create_multiple_steps_different_formats(self):
        """Test creating multiple steps with different fb_publish_status formats."""
        step_data = [
            {"id": 1, "uuid": "s1", "trip_id": 1, "fb_publish_status": 0},
            {"id": 2, "uuid": "s2", "trip_id": 1, "fb_publish_status": "published"},
            {"id": 3, "uuid": "s3", "trip_id": 1, "fb_publish_status": None},
        ]

        steps = [Step(**data) for data in step_data]

        # Integer 0 normalizes to "unpublished"
        assert steps[0].fb_publish_status == "unpublished"
        assert steps[1].fb_publish_status == "published"
        assert steps[2].fb_publish_status is None

    def test_create_multiple_trips_different_formats(self):
        """Test creating multiple trips with different format combinations."""
        trip_data = [
            {
                "id": 1,
                "uuid": "t1",
                "fb_publish_status": 1,
                "featured_priority_for_new_users": True,
            },
            {
                "id": 2,
                "uuid": "t2",
                "fb_publish_status": "published",
                "featured_priority_for_new_users": 3,
            },
            {
                "id": 3,
                "uuid": "t3",
                "fb_publish_status": None,
                "featured_priority_for_new_users": None,
            },
        ]

        trips = [Trip(**data) for data in trip_data]

        # Integer 1 normalizes to "published", True normalizes to 1
        assert trips[0].fb_publish_status == "published"
        assert trips[0].featured_priority_for_new_users == 1
        assert trips[1].fb_publish_status == "published"
        assert trips[1].featured_priority_for_new_users == 3
        assert trips[2].fb_publish_status is None
        assert trips[2].featured_priority_for_new_users is None

    def test_trip_with_nested_steps_mixed_formats(self):
        """Test Trip containing Steps with mixed format fb_publish_status."""
        steps = [
            Step(id=1, uuid="s1", trip_id=1, fb_publish_status=0),
            Step(id=2, uuid="s2", trip_id=1, fb_publish_status="published"),
            Step(id=3, uuid="s3", trip_id=1, fb_publish_status=None),
        ]

        trip = Trip(
            id=1,
            uuid="t1",
            all_steps=steps,
            fb_publish_status=1,
            featured_priority_for_new_users=5,
        )

        assert len(trip.all_steps) == 3
        # Integer 0 normalizes to "unpublished"
        assert trip.all_steps[0].fb_publish_status == "unpublished"
        assert trip.all_steps[1].fb_publish_status == "published"
        assert trip.all_steps[2].fb_publish_status is None
        # Integer 1 normalizes to "published"
        assert trip.fb_publish_status == "published"
        assert trip.featured_priority_for_new_users == 5


class TestInputValidation:
    """Test that models properly validate and accept input formats.

    These tests ensure that the models accept and normalize both legacy and
    modern input formats correctly.
    """

    def test_step_created_successfully_with_legacy_fb_publish_format(self):
        """Test Step creation with legacy fb_publish_status format."""
        step = Step(
            id=1,
            uuid="test",
            trip_id=1,
            name="Test Step",
            fb_publish_status=1,  # legacy integer format
            is_deleted=False,
            views=10,
            comment_count=5,
        )

        assert step.id == 1
        # Integer 1 normalizes to "published"
        assert step.fb_publish_status == "published"
        assert step.views == 10

    def test_trip_created_successfully_with_legacy_format(self):
        """Test Trip creation with legacy field formats."""
        trip = Trip(
            id=1,
            uuid="test",
            name="Test Trip",
            fb_publish_status=0,  # legacy integer format
            featured_priority_for_new_users=True,  # legacy boolean format
            start_date=1640995200.0,
            end_date=1641081600.0,
            step_count=5,
            like_count=10,
        )

        assert trip.id == 1
        # Integer 0 normalizes to "unpublished"
        assert trip.fb_publish_status == "unpublished"
        # Boolean True normalizes to 1
        assert trip.featured_priority_for_new_users == 1
        assert trip.step_count == 5

    def test_step_from_dict_with_legacy_format(self):
        """Test creating Step from dict with legacy format."""
        step_dict = {
            "id": 1,
            "uuid": "test",
            "trip_id": 1,
            "fb_publish_status": 2,
        }

        step = Step(**step_dict)

        # Integer 2 normalizes to "pending"
        assert step.fb_publish_status == "pending"

    def test_trip_from_dict_with_legacy_format(self):
        """Test creating Trip from dict with legacy formats."""
        trip_dict = {
            "id": 1,
            "uuid": "test",
            "fb_publish_status": 1,
            "featured_priority_for_new_users": True,
        }

        trip = Trip(**trip_dict)

        # Integer 1 normalizes to "published"
        assert trip.fb_publish_status == "published"
        # Boolean True normalizes to 1
        assert trip.featured_priority_for_new_users == 1
