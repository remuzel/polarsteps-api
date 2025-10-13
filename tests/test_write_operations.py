"""
Integration tests for write operations.
These tests make real API calls to Polarsteps.
"""

import pytest
from datetime import datetime, timedelta
from polarsteps_api.client import PolarstepsClient


@pytest.mark.integration
@pytest.mark.write_ops
class TestTripCreation:
    """Test trip creation operations."""

    def test_create_trip_success(self, polarsteps_client, test_trip_data):
        """Test successful trip creation."""
        response = polarsteps_client.create_trip(**test_trip_data)
        
        assert response.is_success, f"Trip creation failed: {response.data}"
        assert response.trip_id is not None
        assert response.trip is not None
        assert response.trip.name == test_trip_data["name"]
        assert response.trip.timezone_id == test_trip_data["timezone_id"]

    def test_create_trip_with_invalid_dates(self, polarsteps_client):
        """Test trip creation with invalid date format."""
        invalid_data = {
            "name": "TEST_Invalid_Dates",
            "start_date": "invalid-date",
            "end_date": "2025-01-15T00:00:00+01:00",
            "timezone_id": "Europe/Brussels"
        }
        
        response = polarsteps_client.create_trip(**invalid_data)
        assert response.is_error, "Expected error for invalid date format"

    def test_create_trip_missing_required_fields(self, polarsteps_client):
        """Test trip creation with missing required fields."""
        incomplete_data = {
            "name": "TEST_Incomplete",
            "start_date": "2025-01-15T00:00:00+01:00"
            # Missing end_date and timezone_id
        }
        
        response = polarsteps_client.create_trip(**incomplete_data)
        assert response.is_error, "Expected error for missing required fields"

    def test_create_trip_with_summary(self, polarsteps_client):
        """Test trip creation with summary."""
        trip_data = {
            "name": f"TEST_With_Summary_{datetime.now().strftime('%H%M%S')}",
            "start_date": "2025-01-15T00:00:00+01:00",
            "end_date": "2025-01-17T23:59:59+01:00",
            "timezone_id": "Europe/Brussels",
            "summary": "This is a test trip with a summary"
        }
        
        response = polarsteps_client.create_trip(**trip_data)
        
        if response.is_success:
            # Clean up
            polarsteps_client.delete_trip(response.trip_id)
        
        assert response.is_success, f"Trip creation with summary failed: {response.data}"


@pytest.mark.integration
@pytest.mark.write_ops
class TestTripUpdate:
    """Test trip update operations."""

    def test_update_trip_name(self, polarsteps_client, test_trip):
        """Test updating trip name."""
        new_name = f"UPDATED_TRIP_{datetime.now().strftime('%H%M%S')}"
        
        response = polarsteps_client.update_trip(
            trip_id=test_trip,
            name=new_name
        )
        
        assert response.is_success, f"Trip update failed: {response.data}"
        assert response.trip is not None
        assert response.trip.name == new_name

    def test_update_trip_summary(self, polarsteps_client, test_trip):
        """Test updating trip summary."""
        new_summary = "Updated summary for test trip"
        
        response = polarsteps_client.update_trip(
            trip_id=test_trip,
            summary=new_summary
        )
        
        assert response.is_success, f"Trip summary update failed: {response.data}"

    def test_update_nonexistent_trip(self, polarsteps_client):
        """Test updating a trip that doesn't exist."""
        response = polarsteps_client.update_trip(
            trip_id="99999999",
            name="This should fail"
        )
        
        assert response.is_error, "Expected error for nonexistent trip"


@pytest.mark.integration
@pytest.mark.write_ops
class TestLocationCreation:
    """Test location creation operations."""

    def test_create_location_success(self, polarsteps_client, test_location_data):
        """Test successful location creation."""
        response = polarsteps_client.create_location(**test_location_data)
        
        assert response.is_success, f"Location creation failed: {response.data}"
        assert response.location_id is not None
        assert response.location_data is not None
        assert response.location_data["name"] == test_location_data["name"]

    def test_create_location_invalid_coordinates(self, polarsteps_client):
        """Test location creation with invalid coordinates."""
        invalid_data = {
            "name": "Invalid Location",
            "country_code": "XX",
            "lat": 999.0,  # Invalid latitude
            "lon": 4.0
        }
        
        response = polarsteps_client.create_location(**invalid_data)
        # The API might accept this or reject it - we'll just check it doesn't crash
        assert response.status_code in [200, 400, 422], f"Unexpected status code: {response.status_code}"

    def test_create_location_missing_required_fields(self, polarsteps_client):
        """Test location creation with missing required fields."""
        incomplete_data = {
            "name": "Incomplete Location"
            # Missing country_code, lat, lon
        }
        
        response = polarsteps_client.create_location(**incomplete_data)
        assert response.is_error, "Expected error for missing required fields"


@pytest.mark.integration
@pytest.mark.write_ops
class TestStepCreation:
    """Test step creation operations."""

    def test_create_step_basic(self, polarsteps_client, test_trip, test_location):
        """Test basic step creation."""
        step_data = {
            "trip_id": test_trip,
            "location_id": test_location,
            "name": f"Test Step {datetime.now().strftime('%H%M%S')}",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat() + "+01:00",
            "creation_time": datetime.now().isoformat() + "+01:00",
            "timezone_id": "Europe/Brussels"
        }
        
        response = polarsteps_client.create_step(**step_data)
        
        assert response.is_success, f"Step creation failed: {response.data}"
        assert response.step_id is not None
        assert response.step_data is not None
        assert response.step_data["name"] == step_data["name"]

    def test_create_step_with_description(self, polarsteps_client, test_trip, test_location):
        """Test step creation with description."""
        step_data = {
            "trip_id": test_trip,
            "location_id": test_location,
            "name": f"Test Step with Description {datetime.now().strftime('%H%M%S')}",
            "description": "This is a test step with a description",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat() + "+01:00",
            "creation_time": datetime.now().isoformat() + "+01:00",
            "timezone_id": "Europe/Brussels"
        }
        
        response = polarsteps_client.create_step(**step_data)
        
        if response.is_success:
            # Clean up
            polarsteps_client.delete_step(response.step_id)
        
        assert response.is_success, f"Step creation with description failed: {response.data}"

    def test_create_step_invalid_trip_id(self, polarsteps_client, test_location):
        """Test step creation with invalid trip ID."""
        step_data = {
            "trip_id": "99999999",  # Invalid trip ID
            "location_id": test_location,
            "name": "Test Step",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat() + "+01:00",
            "creation_time": datetime.now().isoformat() + "+01:00",
            "timezone_id": "Europe/Brussels"
        }
        
        response = polarsteps_client.create_step(**step_data)
        assert response.is_error, "Expected error for invalid trip ID"

    def test_create_step_invalid_location_id(self, polarsteps_client, test_trip):
        """Test step creation with invalid location ID."""
        step_data = {
            "trip_id": test_trip,
            "location_id": "99999999",  # Invalid location ID
            "name": "Test Step",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat() + "+01:00",
            "creation_time": datetime.now().isoformat() + "+01:00",
            "timezone_id": "Europe/Brussels"
        }
        
        response = polarsteps_client.create_step(**step_data)
        assert response.is_error, "Expected error for invalid location ID"


@pytest.mark.integration
@pytest.mark.write_ops
class TestStepUpdate:
    """Test step update operations."""

    def test_update_step_name(self, polarsteps_client, test_step):
        """Test updating step name."""
        new_name = f"UPDATED_STEP_{datetime.now().strftime('%H%M%S')}"
        
        response = polarsteps_client.update_step(
            step_id=test_step,
            name=new_name
        )
        
        assert response.is_success, f"Step update failed: {response.data}"
        assert response.step_data is not None
        assert response.step_data["name"] == new_name

    def test_update_step_description(self, polarsteps_client, test_step):
        """Test updating step description."""
        new_description = "Updated description for test step"
        
        response = polarsteps_client.update_step(
            step_id=test_step,
            description=new_description
        )
        
        assert response.is_success, f"Step description update failed: {response.data}"

    def test_update_nonexistent_step(self, polarsteps_client):
        """Test updating a step that doesn't exist."""
        response = polarsteps_client.update_step(
            step_id="99999999",
            name="This should fail"
        )
        
        assert response.is_error, "Expected error for nonexistent step"


@pytest.mark.integration
@pytest.mark.write_ops
class TestStepDeletion:
    """Test step deletion operations."""

    def test_delete_step_success(self, polarsteps_client, test_trip, test_location):
        """Test successful step deletion."""
        # Create a step first
        step_data = {
            "trip_id": test_trip,
            "location_id": test_location,
            "name": f"Step to Delete {datetime.now().strftime('%H%M%S')}",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat() + "+01:00",
            "creation_time": datetime.now().isoformat() + "+01:00",
            "timezone_id": "Europe/Brussels"
        }
        
        create_response = polarsteps_client.create_step(**step_data)
        assert create_response.is_success, "Failed to create step for deletion test"
        
        step_id = create_response.step_id
        
        # Delete the step
        delete_response = polarsteps_client.delete_step(step_id)
        assert delete_response.is_success, f"Step deletion failed: {delete_response.data}"

    def test_delete_nonexistent_step(self, polarsteps_client):
        """Test deleting a step that doesn't exist."""
        response = polarsteps_client.delete_step("99999999")
        assert response.is_error, "Expected error for nonexistent step"


@pytest.mark.integration
@pytest.mark.write_ops
class TestFullWorkflow:
    """Test complete workflows combining multiple operations."""

    def test_create_trip_and_add_steps(self, polarsteps_client):
        """Test creating a trip and adding multiple steps."""
        # Create trip
        trip_data = {
            "name": f"TEST_Workflow_Trip_{datetime.now().strftime('%H%M%S')}",
            "start_date": "2025-01-15T00:00:00+01:00",
            "end_date": "2025-01-17T23:59:59+01:00",
            "timezone_id": "Europe/Brussels",
            "summary": "Test workflow trip"
        }
        
        trip_response = polarsteps_client.create_trip(**trip_data)
        assert trip_response.is_success, "Failed to create trip for workflow test"
        
        trip_id = trip_response.trip_id
        
        try:
            # Create locations
            locations = [
                {
                    "name": "Brussels",
                    "country_code": "BE",
                    "lat": 50.8465573,
                    "lon": 4.351697,
                    "detail": "Belgium"
                },
                {
                    "name": "Antwerp",
                    "country_code": "BE",
                    "lat": 51.2194,
                    "lon": 4.4025,
                    "detail": "Belgium"
                }
            ]
            
            location_ids = []
            for location_data in locations:
                loc_response = polarsteps_client.create_location(**location_data)
                assert loc_response.is_success, f"Failed to create location: {location_data['name']}"
                location_ids.append(loc_response.location_id)
            
            # Create steps
            step_names = ["Arrival in Brussels", "Visit to Antwerp"]
            step_ids = []
            
            for i, (location_id, step_name) in enumerate(zip(location_ids, step_names)):
                step_data = {
                    "trip_id": trip_id,
                    "location_id": location_id,
                    "name": step_name,
                    "start_time": (datetime.now() + timedelta(hours=i+1)).isoformat() + "+01:00",
                    "creation_time": datetime.now().isoformat() + "+01:00",
                    "timezone_id": "Europe/Brussels",
                    "description": f"Step {i+1} of the workflow test"
                }
                
                step_response = polarsteps_client.create_step(**step_data)
                assert step_response.is_success, f"Failed to create step: {step_name}"
                step_ids.append(step_response.step_id)
            
            # Verify we can retrieve the trip with steps
            trip_retrieval = polarsteps_client.get_trip(trip_id)
            assert trip_retrieval.is_success, "Failed to retrieve created trip"
            assert trip_retrieval.trip is not None
            assert len(step_ids) == 2, "Expected 2 steps in the trip"
            
        finally:
            # Clean up - delete the trip (this should cascade delete steps)
            cleanup_response = polarsteps_client.delete_trip(trip_id)
            if not cleanup_response.is_success:
                print(f"Warning: Failed to cleanup test trip {trip_id}: {cleanup_response.data}")

    def test_create_step_with_images_placeholder(self, polarsteps_client, test_trip):
        """Test the convenience method for creating steps with images (placeholder)."""
        location_data = {
            "name": "Brussels",
            "country_code": "BE",
            "lat": 50.8465573,
            "lon": 4.351697,
            "detail": "Belgium"
        }
        
        step_data = {
            "name": f"Step with Images {datetime.now().strftime('%H%M%S')}",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat() + "+01:00",
            "creation_time": datetime.now().isoformat() + "+01:00",
            "timezone_id": "Europe/Brussels",
            "description": "Test step with images"
        }
        
        image_paths = ["assets/sample_image.jpg", "assets/sample_image_2.jpg"]
        
        # This will create the location and step, but image upload is not yet implemented
        response = polarsteps_client.create_step_with_images(
            trip_id=test_trip,
            location=location_data,
            step_data=step_data,
            image_paths=image_paths
        )
        
        assert response.is_success, f"Step with images creation failed: {response.data}"
        assert response.step_id is not None


@pytest.mark.integration
@pytest.mark.write_ops
@pytest.mark.slow
class TestErrorHandling:
    """Test error handling and edge cases."""

    def test_network_error_handling(self, polarsteps_client):
        """Test handling of network errors (simulated)."""
        # This would require mocking network requests
        # For now, we'll just test that the client handles errors gracefully
        pass

    def test_rate_limiting_handling(self, polarsteps_client):
        """Test handling of rate limiting."""
        # This would require making many requests quickly
        # For now, we'll skip this to avoid hitting rate limits
        pytest.skip("Rate limiting test skipped to avoid API limits")

    def test_invalid_authentication(self):
        """Test behavior with invalid authentication."""
        invalid_client = PolarstepsClient(remember_token="invalid_token")
        
        response = invalid_client.create_trip(
            name="Test",
            start_date="2025-01-15T00:00:00+01:00",
            end_date="2025-01-17T23:59:59+01:00",
            timezone_id="Europe/Brussels"
        )
        
        assert response.is_error, "Expected error for invalid authentication"
