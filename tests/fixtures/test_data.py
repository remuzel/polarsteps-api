"""
Test data fixtures and utilities for write operations testing.
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List
import uuid


def load_test_data(filename: str) -> Dict[str, Any]:
    """Load test data from assets directory."""
    assets_dir = Path(__file__).parent.parent.parent / "assets"
    filepath = assets_dir / filename
    
    with open(filepath, 'r') as f:
        return json.load(f)


def generate_test_trip_data() -> Dict[str, Any]:
    """Generate test trip data with current timestamps."""
    now = datetime.now()
    start_date = now + timedelta(days=1)
    end_date = start_date + timedelta(days=2)
    
    return {
        "name": f"TEST_API_TRIP_{now.strftime('%Y%m%d_%H%M%S')}",
        "summary": "Test trip created by API integration tests",
        "start_date": start_date.isoformat() + "+01:00",
        "end_date": end_date.isoformat() + "+01:00",
        "timezone_id": "Europe/Brussels",
        "visibility": 0
    }


def generate_test_location_data() -> Dict[str, Any]:
    """Generate test location data."""
    return {
        "name": "Brussels",
        "country_code": "BE",
        "lat": 50.8465573,
        "lon": 4.351697,
        "detail": "Belgium",
        "full_detail": "Brussels, Brussels-Capital, Belgium"
    }


def generate_test_step_data(trip_id: str, location_id: str) -> Dict[str, Any]:
    """Generate test step data with current timestamps."""
    now = datetime.now()
    start_time = now + timedelta(hours=1)
    
    return {
        "trip_id": trip_id,
        "location_id": location_id,
        "name": f"Test Step {now.strftime('%H:%M:%S')}",
        "description": "Test step created by API integration tests",
        "start_time": start_time.isoformat() + "+01:00",
        "creation_time": now.isoformat() + "+01:00",
        "timezone_id": "Europe/Brussels",
        "step_type": 1
    }


def generate_media_info(image_path: str) -> Dict[str, Any]:
    """Generate media info for image upload."""
    # Generate a UUID for the image
    image_uuid = str(uuid.uuid4())
    
    return {
        "uuid": image_uuid,
        "image_url": f"https://polarsteps.s3.amazonaws.com/user_images/steps/full_res/u_4939430/{image_uuid}_test.jpg",
        "big_thumbnail_url": f"https://polarsteps.s3.amazonaws.com/user_images/steps/large_thumb/u_4939430/{image_uuid}_test.jpg",
        "small_thumbnail_url": f"https://polarsteps.s3.amazonaws.com/user_images/steps/small_thumb/u_4939430/{image_uuid}_test.jpg",
        "full_res_width": 200,
        "full_res_height": 200,
        "order": 0,
        "full_res_unavailable": False
    }


def get_sample_images() -> List[str]:
    """Get list of sample image paths."""
    assets_dir = Path(__file__).parent.parent.parent / "assets"
    image_files = [
        "sample_image.jpg",
        "sample_image_2.jpg",
        "sample_image_3.jpg",
        "brussels_test.jpg",
        "amsterdam_test.jpg"
    ]
    
    return [str(assets_dir / img) for img in image_files if (assets_dir / img).exists()]


def validate_trip_data(data: Dict[str, Any]) -> bool:
    """Validate trip data structure."""
    required_fields = ["name", "start_date", "end_date", "timezone_id"]
    return all(field in data for field in required_fields)


def validate_location_data(data: Dict[str, Any]) -> bool:
    """Validate location data structure."""
    required_fields = ["name", "country_code", "lat", "lon"]
    if not all(field in data for field in required_fields):
        return False
    
    # Validate coordinate ranges
    lat = data["lat"]
    lon = data["lon"]
    return -90 <= lat <= 90 and -180 <= lon <= 180


def validate_step_data(data: Dict[str, Any]) -> bool:
    """Validate step data structure."""
    required_fields = ["trip_id", "location_id", "name", "start_time", "creation_time", "timezone_id"]
    return all(field in data for field in required_fields)


def cleanup_test_trips(client, prefix: str = "TEST_API_TRIP_"):
    """Clean up test trips (use with caution!)."""
    # This is a placeholder - in a real implementation, you'd need to:
    # 1. Get all trips for the user
    # 2. Filter for test trips with the prefix
    # 3. Delete them one by one
    # For safety, we'll skip this for now
    pass


def format_iso_datetime(dt: datetime, timezone: str = "+01:00") -> str:
    """Format datetime as ISO string with timezone."""
    return dt.isoformat() + timezone


def parse_iso_datetime(iso_string: str) -> datetime:
    """Parse ISO datetime string."""
    # Remove timezone info for parsing
    if '+' in iso_string:
        iso_string = iso_string.split('+')[0]
    elif 'Z' in iso_string:
        iso_string = iso_string.replace('Z', '')
    
    return datetime.fromisoformat(iso_string)
