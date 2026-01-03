"""Simple test script for the License Plate OCR API."""
import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")


def test_static_image(image_path: str):
    """Test static image endpoint."""
    print(f"Testing static image endpoint with: {image_path}")
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': (image_path, f, 'image/jpeg')}
            response = requests.post(f"{BASE_URL}/static", files=files)
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")
        return response.json()
    except FileNotFoundError:
        print(f"Error: File not found: {image_path}\n")
    except Exception as e:
        print(f"Error: {str(e)}\n")


def test_live_frame(frame_path: str):
    """Test live frame endpoint."""
    print(f"Testing live frame endpoint with: {frame_path}")
    
    try:
        with open(frame_path, 'rb') as f:
            files = {'frame': (frame_path, f, 'image/jpeg')}
            response = requests.post(f"{BASE_URL}/live", files=files)
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")
        return response.json()
    except FileNotFoundError:
        print(f"Error: File not found: {frame_path}\n")
    except Exception as e:
        print(f"Error: {str(e)}\n")


if __name__ == "__main__":
    print("=" * 50)
    print("License Plate OCR API Test Script")
    print("=" * 50)
    print()
    
    # Test health endpoint
    test_health()
    
    # Test static image (replace with your image path)
    # test_static_image("path/to/your/license_plate_image.jpg")
    
    # Test live frame (replace with your frame path)
    # test_live_frame("path/to/your/video_frame.jpg")
    
    print("=" * 50)
    print("Tests completed!")
    print("=" * 50)
    print("\nTo test with actual images:")
    print("1. Uncomment the test_static_image() or test_live_frame() calls")
    print("2. Replace the image path with your actual image file path")
    print("3. Run the script again")

