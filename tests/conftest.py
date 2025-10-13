"""
Pytest configuration and fixtures for integration tests.
"""

import os
import pytest
from polarsteps_api.client import PolarstepsClient
from tests.fixtures.test_data import (
    generate_test_trip_data,
    generate_test_location_data,
    generate_test_step_data,
    get_sample_images,
    cleanup_test_trips
)


@pytest.fixture(scope="session")
def polarsteps_client():
    """Create a PolarstepsClient instance for testing."""
    remember_token = os.environ.get("POLARSTEPS_REMEMBER_TOKEN")
    if not remember_token:
        pytest.skip("POLARSTEPS_REMEMBER_TOKEN environment variable not set")
    
    return PolarstepsClient(remember_token=remember_token)


@pytest.fixture
def test_trip_data():
    """Generate fresh test trip data for each test."""
    return generate_test_trip_data()


@pytest.fixture
def test_location_data():
    """Generate test location data."""
    return generate_test_location_data()


@pytest.fixture
def sample_images():
    """Get list of sample image paths."""
    return get_sample_images()


@pytest.fixture
def test_trip(polarsteps_client, test_trip_data):
    """Create a test trip and clean it up after the test."""
    # Create the trip
    response = polarsteps_client.create_trip(**test_trip_data)
    
    if not response.is_success:
        pytest.skip(f"Failed to create test trip: {response.data}")
    
    trip_id = response.trip_id
    yield trip_id
    
    # Clean up - delete the test trip
    try:
        delete_response = polarsteps_client.delete_trip(trip_id)
        if not delete_response.is_success:
            print(f"Warning: Failed to delete test trip {trip_id}: {delete_response.data}")
    except Exception as e:
        print(f"Warning: Error deleting test trip {trip_id}: {e}")


@pytest.fixture
def test_location(polarsteps_client, test_location_data):
    """Create a test location."""
    response = polarsteps_client.create_location(**test_location_data)
    
    if not response.is_success:
        pytest.skip(f"Failed to create test location: {response.data}")
    
    return response.location_id


@pytest.fixture
def test_step(polarsteps_client, test_trip, test_location):
    """Create a test step and clean it up after the test."""
    step_data = generate_test_step_data(test_trip, test_location)
    
    # Create the step
    response = polarsteps_client.create_step(**step_data)
    
    if not response.is_success:
        pytest.skip(f"Failed to create test step: {response.data}")
    
    step_id = response.step_id
    yield step_id
    
    # Clean up - delete the test step
    try:
        delete_response = polarsteps_client.delete_step(step_id)
        if not delete_response.is_success:
            print(f"Warning: Failed to delete test step {step_id}: {delete_response.data}")
    except Exception as e:
        print(f"Warning: Error deleting test step {step_id}: {e}")


@pytest.fixture(autouse=True)
def cleanup_after_tests(polarsteps_client):
    """Clean up any remaining test data after all tests."""
    yield
    # This runs after all tests in the session
    # For safety, we'll skip automatic cleanup for now
    # cleanup_test_trips(polarsteps_client)


# Test markers
pytest_plugins = []


def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test (requires real API calls)"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "write_ops: mark test as write operation test"
    )
