# Laravel Integration Guide

This document explains how to send video frames and images from Laravel to the Malaysia License Plate OCR API.

## Prerequisites

- Laravel application
- PHP cURL or Guzzle HTTP client
- Access to the OCR API (running on `http://localhost:8000` or your server URL)

## Installation

### Using Guzzle (Recommended)

```bash
composer require guzzlehttp/guzzle
```

## Sending Static Images

### Method 1: Using Guzzle HTTP Client

```php
<?php

use Illuminate\Support\Facades\Http;
use Illuminate\Http\Request;

class LicensePlateController extends Controller
{
    public function processImage(Request $request)
    {
        // Validate that file is uploaded
        $request->validate([
            'image' => 'required|image|mimes:jpeg,jpg,png,heic,heif|max:10240'
        ]);
        
        try {
            // Get the uploaded file
            $image = $request->file('image');
            
            // Send to OCR API
            $response = Http::attach(
                'file', 
                file_get_contents($image->getRealPath()),
                $image->getClientOriginalName()
            )->post('http://localhost:8000/static');
            
            if ($response->successful()) {
                $data = $response->json();
                return response()->json([
                    'success' => true,
                    'number_plate' => $data['number_plate'],
                    'confidence_rate' => $data['confidence_rate']
                ]);
            } else {
                return response()->json([
                    'success' => false,
                    'error' => $response->body()
                ], $response->status());
            }
        } catch (\Exception $e) {
            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}
```

### Method 2: Using cURL

```php
<?php

public function processImageWithCurl(Request $request)
{
    $request->validate([
        'image' => 'required|image|mimes:jpeg,jpg,png,heic,heif|max:10240'
    ]);
    
    $image = $request->file('image');
    $imagePath = $image->getRealPath();
    $imageName = $image->getClientOriginalName();
    
    $curl = curl_init();
    
    curl_setopt_array($curl, [
        CURLOPT_URL => 'http://localhost:8000/static',
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => [
            'file' => new \CURLFile($imagePath, $image->getMimeType(), $imageName)
        ],
        CURLOPT_HTTPHEADER => [
            'Accept: application/json'
        ]
    ]);
    
    $response = curl_exec($curl);
    $httpCode = curl_getinfo($curl, CURLINFO_HTTP_CODE);
    curl_close($curl);
    
    if ($httpCode === 200) {
        $data = json_decode($response, true);
        return response()->json([
            'success' => true,
            'number_plate' => $data['number_plate'],
            'confidence_rate' => $data['confidence_rate']
        ]);
    } else {
        return response()->json([
            'success' => false,
            'error' => $response
        ], $httpCode);
    }
}
```

## Sending Live Video Frames

For live video processing, you need to capture frames from the video stream and send them to the `/live` endpoint.

### Method 1: Using Guzzle for Video Frames

```php
<?php

use Illuminate\Support\Facades\Http;

class VideoStreamController extends Controller
{
    public function processVideoFrame($frameData)
    {
        // $frameData should be JPEG-encoded frame as binary data
        // This could come from a video stream, camera feed, etc.
        
        try {
            $response = Http::attach(
                'frame',
                $frameData,
                'frame.jpg',
                ['Content-Type' => 'image/jpeg']
            )->post('http://localhost:8000/live');
            
            if ($response->successful()) {
                return $response->json();
            } else {
                return [
                    'success' => false,
                    'error' => $response->body()
                ];
            }
        } catch (\Exception $e) {
            return [
                'success' => false,
                'error' => $e->getMessage()
            ];
        }
    }
    
    /**
     * Example: Process video file frame by frame
     */
    public function processVideoFile(Request $request)
    {
        $request->validate([
            'video' => 'required|mimes:mp4,avi,mov|max:102400'
        ]);
        
        $video = $request->file('video');
        $videoPath = $video->store('temp');
        $fullPath = storage_path('app/' . $videoPath);
        
        // Use FFmpeg to extract frames (requires FFmpeg installed)
        // This is a simplified example
        $results = [];
        
        // For each frame in video:
        // 1. Extract frame as JPEG
        // 2. Send to OCR API
        // 3. Collect results
        
        // Example frame extraction (pseudo-code):
        // $frame = extractFrameFromVideo($fullPath, $frameNumber);
        // $result = $this->processVideoFrame($frame);
        // $results[] = $result;
        
        return response()->json([
            'success' => true,
            'results' => $results
        ]);
    }
}
```

### Method 2: Real-time Camera Feed Processing

If you're processing a live camera feed, you'll need to:

1. Capture frames from the camera
2. Encode frames as JPEG
3. Send to the API
4. Process response

```php
<?php

class CameraController extends Controller
{
    /**
     * Process camera feed (example using webcam via JavaScript)
     * 
     * This endpoint receives frames from frontend
     */
    public function processCameraFrame(Request $request)
    {
        // Frontend sends base64 encoded frame
        $request->validate([
            'frame' => 'required|string'
        ]);
        
        // Decode base64 to binary
        $frameData = base64_decode($request->input('frame'));
        
        // Send to OCR API
        $response = Http::attach(
            'frame',
            $frameData,
            'frame.jpg',
            ['Content-Type' => 'image/jpeg']
        )->post('http://localhost:8000/live');
        
        return $response->json();
    }
}
```

## Frontend Integration (JavaScript)

### Sending Static Image

```javascript
// HTML
<input type="file" id="imageInput" accept="image/jpeg,image/png,image/heic">

// JavaScript
document.getElementById('imageInput').addEventListener('change', async function(e) {
    const file = e.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('http://localhost:8000/static', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        console.log('Detected Plate:', data.number_plate);
        console.log('Confidence:', data.confidence_rate);
    } catch (error) {
        console.error('Error:', error);
    }
});
```

### Sending Live Video Frames

```javascript
// Capture video from webcam
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        video.srcObject = stream;
        video.play();
        
        // Capture frame every second
        setInterval(() => {
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            ctx.drawImage(video, 0, 0);
            
            // Convert canvas to blob
            canvas.toBlob(async (blob) => {
                const formData = new FormData();
                formData.append('frame', blob, 'frame.jpg');
                
                try {
                    const response = await fetch('http://localhost:8000/live', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const data = await response.json();
                    console.log('Detected Plate:', data.number_plate);
                    console.log('Confidence:', data.confidence_rate);
                } catch (error) {
                    console.error('Error:', error);
                }
            }, 'image/jpeg', 0.9);
        }, 1000); // Every 1 second
    });
```

## Route Configuration

Add routes to your `routes/web.php` or `routes/api.php`:

```php
<?php

use App\Http\Controllers\LicensePlateController;
use App\Http\Controllers\VideoStreamController;

// For static images
Route::post('/ocr/image', [LicensePlateController::class, 'processImage']);

// For video frames
Route::post('/ocr/video-frame', [VideoStreamController::class, 'processVideoFrame']);

// For camera feed
Route::post('/ocr/camera', [CameraController::class, 'processCameraFrame']);
```

## Error Handling

Always implement proper error handling:

```php
<?php

try {
    $response = Http::timeout(30)->attach(
        'file', 
        file_get_contents($image->getRealPath()),
        $image->getClientOriginalName()
    )->post('http://localhost:8000/static');
    
    if ($response->successful()) {
        $data = $response->json();
        // Process successful response
    } else {
        // Handle API error
        Log::error('OCR API Error', [
            'status' => $response->status(),
            'body' => $response->body()
        ]);
    }
} catch (\Illuminate\Http\Client\ConnectionException $e) {
    // Handle connection error
    Log::error('OCR API Connection Error', ['error' => $e->getMessage()]);
} catch (\Exception $e) {
    // Handle other errors
    Log::error('OCR Processing Error', ['error' => $e->getMessage()]);
}
```

## Configuration

Create a configuration file `config/ocr.php`:

```php
<?php

return [
    'api_url' => env('OCR_API_URL', 'http://localhost:8000'),
    'timeout' => env('OCR_API_TIMEOUT', 30),
    'max_file_size' => env('OCR_MAX_FILE_SIZE', 10240), // KB
];
```

Add to `.env`:

```env
OCR_API_URL=http://localhost:8000
OCR_API_TIMEOUT=30
OCR_MAX_FILE_SIZE=10240
```

## Best Practices

1. **File Size Limits**: Set appropriate file size limits to prevent memory issues
2. **Timeout Settings**: Configure appropriate timeout values for API calls
3. **Error Logging**: Log all errors for debugging
4. **Rate Limiting**: Implement rate limiting if processing many requests
5. **Caching**: Consider caching results for static images if needed
6. **Async Processing**: For video processing, consider using queues for better performance

## Testing

### Test Static Image Endpoint

```php
<?php

// tests/Feature/LicensePlateTest.php
use Illuminate\Http\UploadedFile;
use Tests\TestCase;

class LicensePlateTest extends TestCase
{
    public function test_static_image_processing()
    {
        $image = UploadedFile::fake()->image('license_plate.jpg');
        
        $response = $this->postJson('/ocr/image', [
            'image' => $image
        ]);
        
        $response->assertStatus(200)
                 ->assertJsonStructure([
                     'success',
                     'number_plate',
                     'confidence_rate'
                 ]);
    }
}
```

## Troubleshooting

### Common Issues

1. **Connection Refused**: Ensure the OCR API is running
2. **Timeout Errors**: Increase timeout or optimize image size
3. **Memory Issues**: Process images in smaller batches
4. **Format Errors**: Ensure images are in supported formats (JPG, PNG, HEIC)

### Debug Mode

Enable detailed logging:

```php
Http::fake([
    'localhost:8000/*' => Http::response(['number_plate' => 'TEST123', 'confidence_rate' => 0.95], 200)
]);
```

