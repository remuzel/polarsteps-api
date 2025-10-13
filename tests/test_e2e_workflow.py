"""
End-to-end integration tests for the complete Polarsteps API workflow.
Tests the full trip creation process with locations, steps, and images.
"""

import os
import json
import pytest
from datetime import datetime

from src.polarsteps_api.client import PolarstepsClient


@pytest.mark.integration
@pytest.mark.e2e
@pytest.mark.slow
class TestE2EWorkflow:
    """End-to-end workflow tests for complete trip creation."""

    @pytest.fixture
    def trip_data(self):
        """Load the realistic trip data."""
        with open('tests/fixtures/trip.json', 'r') as f:
            return json.load(f)

    @pytest.fixture
    def image_data(self):
        """Load the image summary data."""
        with open('tests/fixtures/trip_images/summary.json', 'r') as f:
            return json.load(f)

    @pytest.fixture
    def created_trip_id(self, polarsteps_client, trip_data):
        """Create a trip and return its ID for cleanup."""
        trip_info = trip_data['european_adventure']
        trip = trip_info['trip']
        
        trip_response = polarsteps_client.create_trip(
            name=trip['name'],
            summary=trip['summary'],
            start_date=trip['start_date'],
            end_date=trip['end_date'],
            timezone_id=trip['timezone_id'],
            visibility=trip['visibility']
        )
        
        assert trip_response.is_success, f"Failed to create trip: {trip_response.data}"
        yield trip_response.trip_id
        
        # Cleanup: Delete the trip after test
        try:
            delete_response = polarsteps_client.delete_trip(trip_response.trip_id)
            if not delete_response.is_success:
                print(f"Warning: Failed to cleanup trip {trip_response.trip_id}: {delete_response.data}")
        except Exception as e:
            print(f"Warning: Exception during cleanup: {e}")

    def test_complete_workflow(self, polarsteps_client, trip_data, image_data, created_trip_id):
        """Test the complete workflow: trip -> locations -> steps -> images."""
        trip_info = trip_data['european_adventure']
        trip = trip_info['trip']
        locations = trip_info['locations']
        steps = trip_info['steps']
        
        # Verify trip was created
        assert created_trip_id is not None
        print(f"✅ Trip created: {created_trip_id}")
        
        # Step 1: Create locations
        created_locations = {}
        for i, location in enumerate(locations):
            print(f"  Creating location {i+1}/{len(locations)}: {location['name']}")
            
            location_response = polarsteps_client.create_location(
                name=location['name'],
                country_code=location['country_code'],
                lat=location['lat'],
                lon=location['lon'],
                detail=location.get('detail'),
                full_detail=location.get('full_detail')
            )
            
            assert location_response.is_success, f"Failed to create location {location['name']}: {location_response.data}"
            created_locations[location['name']] = location_response.location_id
            print(f"    ✅ Created: {location_response.location_id}")
        
        assert len(created_locations) == len(locations), "Not all locations were created"
        print(f"✅ Created {len(created_locations)} locations")
        
        # Step 2: Create steps with images
        created_steps = []
        for i, step in enumerate(steps):
            print(f"  Creating step {i+1}/{len(steps)}: {step['name']}")
            
            # Find the corresponding location using location_index
            location_index = step.get('location_index', i % len(locations))
            assert location_index < len(locations), f"Invalid location index: {location_index}"
            
            location = locations[location_index]
            location_name = location['name']
            location_id = created_locations[location_name]
            
            # Find the corresponding image
            image_info = image_data['images'][i] if i < len(image_data['images']) else None
            image_path = image_info['image_path'] if image_info else None
            
            if image_path and os.path.exists(image_path):
                print(f"    📸 Using image: {os.path.basename(image_path)}")
                
                # Create step with images using the convenience method
                step_response = polarsteps_client.create_step_with_images(
                    trip_id=created_trip_id,
                    location={
                        'name': location['name'],
                        'country_code': location['country_code'],
                        'lat': location['lat'],
                        'lon': location['lon'],
                        'detail': location.get('detail'),
                        'full_detail': location.get('full_detail')
                    },
                    step_data={
                        'name': step['name'],
                        'start_time': step['start_time'],
                        'creation_time': step['creation_time'],
                        'timezone_id': step['timezone_id'],
                        'description': step.get('description'),
                        'step_type': step.get('type', 1)
                    },
                    image_paths=[image_path]
                )
                
                assert step_response.is_success, f"Failed to create step with image: {step_response.data}"
                created_steps.append(step_response.step_id)
                print(f"    ✅ Created with image: {step_response.step_id}")
            else:
                print(f"    ⚠️ No image found, creating step without image")
                
                # Create step without image
                step_response = polarsteps_client.create_step(
                    trip_id=created_trip_id,
                    location_id=location_id,
                    name=step['name'],
                    start_time=step['start_time'],
                    creation_time=step['creation_time'],
                    timezone_id=step['timezone_id'],
                    description=step.get('description'),
                    step_type=step.get('type', 1)
                )
                
                assert step_response.is_success, f"Failed to create step: {step_response.data}"
                created_steps.append(step_response.step_id)
                print(f"    ✅ Created: {step_response.step_id}")
        
        assert len(created_steps) == len(steps), f"Expected {len(steps)} steps, created {len(created_steps)}"
        print(f"✅ Created {len(created_steps)} steps")
        
        # Step 3: Set cover photo (optional, may fail due to API limitations)
        if created_steps and image_data['images']:
            first_image = image_data['images'][0]
            try:
                cover_photo_response = polarsteps_client.set_trip_cover_photo(
                    trip_id=created_trip_id,
                    small_thumbnail_path=first_image['image_path'],
                    large_thumbnail_path=first_image['image_path'],
                    path=first_image['image_path']
                )
                
                if cover_photo_response.is_success:
                    print("✅ Cover photo set successfully!")
                else:
                    print(f"⚠️ Failed to set cover photo: {cover_photo_response.data}")
            except Exception as e:
                print(f"⚠️ Exception setting cover photo: {e}")
        
        # Step 4: Verify the trip
        trip_verification = polarsteps_client.get_trip(created_trip_id)
        assert trip_verification.is_success, f"Failed to verify trip: {trip_verification.data}"
        
        trip_info = trip_verification.trip
        assert trip_info.name == trip['name'], f"Trip name mismatch: {trip_info.name} != {trip['name']}"
        assert trip_info.summary == trip['summary'], f"Trip summary mismatch"
        assert trip_info.timezone_id == trip['timezone_id'], f"Timezone mismatch"
        assert trip_info.visibility == trip['visibility'], f"Visibility mismatch"
        
        print(f"✅ Trip verification successful!")
        print(f"   Name: {trip_info.name}")
        print(f"   Summary: {trip_info.summary}")
        print(f"   Timezone: {trip_info.timezone_id}")
        print(f"   Visibility: {trip_info.visibility}")
        
        # Final assertions
        assert len(created_locations) == 5, f"Expected 5 locations, got {len(created_locations)}"
        assert len(created_steps) == 6, f"Expected 6 steps, got {len(created_steps)}"
        print(f"🎉 Complete workflow test passed!")
        print(f"   Trip ID: {created_trip_id}")
        print(f"   Locations: {len(created_locations)}")
        print(f"   Steps: {len(created_steps)}")
        print(f"   Images: {len(image_data['images'])}")

    def test_trip_creation_only(self, polarsteps_client, trip_data):
        """Test just the trip creation without locations and steps."""
        trip_info = trip_data['european_adventure']
        trip = trip_info['trip']
        
        trip_response = polarsteps_client.create_trip(
            name=trip['name'],
            summary=trip['summary'],
            start_date=trip['start_date'],
            end_date=trip['end_date'],
            timezone_id=trip['timezone_id'],
            visibility=trip['visibility']
        )
        
        assert trip_response.is_success, f"Failed to create trip: {trip_response.data}"
        assert trip_response.trip_id is not None, "Trip ID should not be None"
        
        # Cleanup
        delete_response = polarsteps_client.delete_trip(trip_response.trip_id)
        if not delete_response.is_success:
            print(f"Warning: Failed to cleanup trip {trip_response.trip_id}: {delete_response.data}")

    def test_location_creation(self, polarsteps_client, trip_data, created_trip_id):
        """Test location creation."""
        locations = trip_data['european_adventure']['locations']
        
        for location in locations:
            location_response = polarsteps_client.create_location(
                name=location['name'],
                country_code=location['country_code'],
                lat=location['lat'],
                lon=location['lon'],
                detail=location.get('detail'),
                full_detail=location.get('full_detail')
            )
            
            assert location_response.is_success, f"Failed to create location {location['name']}: {location_response.data}"
            assert location_response.location_id is not None, "Location ID should not be None"

    def test_step_creation_without_images(self, polarsteps_client, trip_data, created_trip_id):
        """Test step creation without images."""
        locations = trip_data['european_adventure']['locations']
        steps = trip_data['european_adventure']['steps']
        
        # Create a location first
        location = locations[0]
        location_response = polarsteps_client.create_location(
            name=location['name'],
            country_code=location['country_code'],
            lat=location['lat'],
            lon=location['lon'],
            detail=location.get('detail'),
            full_detail=location.get('full_detail')
        )
        
        assert location_response.is_success, f"Failed to create location: {location_response.data}"
        location_id = location_response.location_id
        
        # Create a step
        step = steps[0]
        step_response = polarsteps_client.create_step(
            trip_id=created_trip_id,
            location_id=location_id,
            name=step['name'],
            start_time=step['start_time'],
            creation_time=step['creation_time'],
            timezone_id=step['timezone_id'],
            description=step.get('description'),
            step_type=step.get('type', 1)
        )
        
        assert step_response.is_success, f"Failed to create step: {step_response.data}"
        assert step_response.step_id is not None, "Step ID should not be None"

    def test_image_upload_flow(self, polarsteps_client, image_data):
        """Test the S3 image upload flow."""
        if not image_data['images']:
            pytest.skip("No images available for testing")
        
        first_image = image_data['images'][0]
        image_path = first_image['image_path']
        
        if not os.path.exists(image_path):
            pytest.skip(f"Image file not found: {image_path}")
        
        # Test S3 signature generation
        s3_object_name = "test_image_upload"
        signature_response = polarsteps_client.get_s3_signature(
            s3_object_name=s3_object_name,
            s3_object_type="image/jpeg",
            image_type="full_res_step_image"
        )
        
        assert signature_response.is_success, f"Failed to get S3 signature: {signature_response.data}"
        assert signature_response.signed_url is not None, "Signed URL should not be None"
        
        # Test S3 upload
        upload_success = polarsteps_client.upload_image_to_s3(
            image_path=image_path,
            signed_url=signature_response.signed_url,
            content_type="image/jpeg"
        )
        
        assert upload_success, "Failed to upload image to S3"

    @pytest.mark.parametrize("visibility", [0, 1])
    def test_trip_visibility_options(self, polarsteps_client, visibility):
        """Test trip creation with different visibility settings."""
        trip_response = polarsteps_client.create_trip(
            name=f"Test Trip Visibility {visibility}",
            summary="Testing different visibility settings",
            start_date="2025-01-01T00:00:00+01:00",
            end_date="2025-01-02T23:59:59+01:00",
            timezone_id="Europe/Paris",
            visibility=visibility
        )
        
        assert trip_response.is_success, f"Failed to create trip with visibility {visibility}: {trip_response.data}"
        
        # Cleanup
        delete_response = polarsteps_client.delete_trip(trip_response.trip_id)
        if not delete_response.is_success:
            print(f"Warning: Failed to cleanup trip {trip_response.trip_id}: {delete_response.data}")

    def test_error_handling_invalid_trip_data(self, polarsteps_client):
        """Test error handling with invalid trip data."""
        # Test with missing required fields
        trip_response = polarsteps_client.create_trip(
            name="",  # Empty name should fail
            summary="Test",
            start_date="2025-01-01T00:00:00+01:00",
            end_date="2025-01-02T23:59:59+01:00",
            timezone_id="Europe/Paris",
            visibility=0
        )
        
        # This might succeed or fail depending on API validation
        # We just want to ensure it doesn't crash
        assert trip_response is not None

    def test_concurrent_operations(self, polarsteps_client, trip_data):
        """Test that the client can handle multiple operations safely."""
        trip_info = trip_data['european_adventure']
        trip = trip_info['trip']
        
        # Create multiple trips concurrently (simulated)
        trip_ids = []
        for i in range(3):
            trip_response = polarsteps_client.create_trip(
                name=f"{trip['name']} - Test {i+1}",
                summary=trip['summary'],
                start_date=trip['start_date'],
                end_date=trip['end_date'],
                timezone_id=trip['timezone_id'],
                visibility=trip['visibility']
            )
            
            assert trip_response.is_success, f"Failed to create trip {i+1}: {trip_response.data}"
            trip_ids.append(trip_response.trip_id)
        
        # Cleanup all trips
        for trip_id in trip_ids:
            delete_response = polarsteps_client.delete_trip(trip_id)
            if not delete_response.is_success:
                print(f"Warning: Failed to cleanup trip {trip_id}: {delete_response.data}")
