# Polarsteps API Client

A comprehensive Python client for the Polarsteps API, supporting both read and write operations including trip creation, step management, and image uploads.

## Features

### Read Operations
- Get user information and statistics
- Fetch trip details and metadata
- Retrieve trip lists and user data

### Write Operations
- Create new trips with full metadata
- Add locations with coordinates and details
- Create steps with timestamps and descriptions
- Upload images to S3 and attach to steps
- Set trip cover photos
- Update and delete trips, locations, and steps

### Image Management
- S3 signature generation for secure uploads
- Automatic image processing and thumbnail generation
- Support for multiple image formats
- Convenience methods for step creation with images

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd polarsteps-api

# Install dependencies
uv sync

# Set up environment variables
cp .env.example .env
# Edit .env with your Polarsteps credentials
```

## Configuration

Create a `.env` file with your Polarsteps credentials:

```env
POLARSTEPS_REMEMBER_TOKEN=your_remember_token_here
POLARSTEPS_USERNAME=your_username_here
```

## Usage

### Basic Usage

```python
from src.polarsteps_api.client import PolarstepsClient

# Initialize client
client = PolarstepsClient()

# Read operations
user = client.get_user()
trips = client.get_trips()

# Write operations
trip = client.create_trip(
    name="My Adventure",
    summary="An amazing journey",
    start_date="2025-01-01T00:00:00+01:00",
    end_date="2025-01-07T23:59:59+01:00",
    timezone_id="Europe/Paris",
    visibility=0
)

# Create location
location = client.create_location(
    name="Paris",
    country_code="FR",
    lat=48.8566,
    lon=2.3522,
    detail="France",
    full_detail="Paris, Île-de-France, France"
)

# Create step with image
step = client.create_step_with_images(
    trip_id=trip.trip_id,
    location={
        "name": "Paris",
        "country_code": "FR",
        "lat": 48.8566,
        "lon": 2.3522
    },
    step_data={
        "name": "Eiffel Tower Visit",
        "start_time": "2025-01-01T10:00:00+01:00",
        "creation_time": "2025-01-01T10:05:00+01:00",
        "timezone_id": "Europe/Paris",
        "description": "Visited the iconic Eiffel Tower"
    },
    image_paths=["path/to/image.jpg"]
)
```

### Demo Scripts

Run the complete workflow demonstration:

```bash
# Full workflow with realistic data
uv run python demo_full_flow.py
```

This will create a complete 10-day European adventure trip with 26 steps, locations, and images.

## Project Structure

```
polarsteps-api/
├── src/polarsteps_api/          # Main API client package
│   ├── client.py                # Main client class
│   └── models/                  # Data models
│       ├── base.py             # Base request/response classes
│       ├── request.py          # API request models
│       ├── response.py         # API response models
│       ├── trip.py             # Trip data models
│       └── user.py             # User data models
├── tests/                       # Test suite
│   ├── test_client.py          # Client tests
│   ├── test_write_operations.py # Write operation tests
│   └── fixtures/               # Test data
├── tests/fixtures/              # Test data and sample images
│   ├── trip.json               # Realistic trip data
│   └── trip_images/            # Sample images
├── demo_full_flow.py           # Complete workflow demo
└── pyproject.toml              # Project configuration
```

## API Endpoints

The client supports the following Polarsteps API endpoints:

### Read Operations
- `GET /currentuser` - Get current user information
- `GET /trips/{trip_id}` - Get trip details
- `GET /trips` - Get user's trips

### Write Operations
- `POST /trips` - Create new trip
- `PUT /trips/{trip_id}` - Update trip
- `DELETE /trips/{trip_id}` - Delete trip
- `POST /locations` - Create location
- `POST /steps` - Create step
- `POST /steps/addmedia` - Add media to step
- `POST /trips/{trip_id}/cover_photo` - Set cover photo
- `GET /sign_s3` - Get S3 upload signature

## Authentication

The client uses cookie-based authentication with a `remember_token`. This token is obtained by logging into the Polarsteps web interface and extracting it from the browser cookies.

## Image Upload Flow

The image upload process involves several steps:

1. **Get S3 Signature**: Request a signed URL from Polarsteps
2. **Upload to S3**: Upload the image directly to Amazon S3
3. **Attach to Step**: Link the uploaded image to a step via the API

The client handles this entire flow automatically in the `create_step_with_images` method.

## Testing

Run the test suite:

```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest -m integration  # Integration tests
uv run pytest -m write_ops    # Write operation tests
```

## Sample Data

The project includes realistic sample data for testing:

- **European Adventure Trip**: A 6-day journey through Paris, Nice, Milan, Florence, and Rome
- **6 Steps**: Each with detailed descriptions and timestamps
- **5 Locations**: Major European cities with coordinates
- **6 Images**: High-quality stock photos for each step

## License

This project is for educational and personal use. Please respect Polarsteps' terms of service when using this API client.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Disclaimer

This is an unofficial API client. Use at your own risk and in accordance with Polarsteps' terms of service.
