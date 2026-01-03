# Frontend Integration Guide

This document explains how to integrate the Malaysia License Plate OCR API with your frontend application, including how to receive and display the annotated images with polygons and labels.

## API Response Format

Both `/static` and `/live` endpoints return a JSON response with the following structure:

```json
{
  "number_plate": "ABC1234",
  "confidence_rate": 0.95,
  "annotated_image": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ..."
}
```

### Response Fields

- **`number_plate`** (string): The detected license plate number. Empty string if no plate detected.
- **`confidence_rate`** (float): Confidence score from 0.0 to 1.0 (0% to 100%).
- **`annotated_image`** (string | null): Base64-encoded JPEG image with:
  - Green polygon drawn around the detected license plate
  - Label showing "Plate: {number_plate}"
  - Label showing "Confidence: {confidence_rate}%"
  - Format: `data:image/jpeg;base64,{base64_string}`
  - `null` if no plate detected or if image encoding fails

## Visual Elements in Annotated Image

The annotated image includes:

1. **Green Polygon**: Drawn around the detected license plate region
2. **Number Plate Label**: Text showing "Plate: {detected_number}"
3. **Confidence Label**: Text showing "Confidence: {percentage}%"

Both labels are displayed in green color near the polygon.

## Frontend Implementation Examples

### JavaScript/TypeScript (Fetch API)

#### Static Image Upload

```javascript
async function processStaticImage(file) {
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const response = await fetch('http://localhost:8000/static', {
      method: 'POST',
      body: formData
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    
    // Display results
    console.log('Detected Plate:', data.number_plate);
    console.log('Confidence:', data.confidence_rate);
    
    // Display annotated image if available
    if (data.annotated_image) {
      const img = document.createElement('img');
      img.src = data.annotated_image; // Direct use of data URI
      img.alt = 'Annotated License Plate';
      document.body.appendChild(img);
    }
    
    return data;
  } catch (error) {
    console.error('Error processing image:', error);
    throw error;
  }
}

// Usage
const fileInput = document.getElementById('imageInput');
fileInput.addEventListener('change', async (e) => {
  const file = e.target.files[0];
  if (file) {
    await processStaticImage(file);
  }
});
```

#### Live Video Frame Processing

```javascript
async function processLiveFrame(videoElement) {
  // Capture frame from video
  const canvas = document.createElement('canvas');
  canvas.width = videoElement.videoWidth;
  canvas.height = videoElement.videoHeight;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(videoElement, 0, 0);
  
  // Convert to blob
  const blob = await new Promise(resolve => {
    canvas.toBlob(resolve, 'image/jpeg', 0.9);
  });
  
  // Send to API
  const formData = new FormData();
  formData.append('frame', blob, 'frame.jpg');
  
  try {
    const response = await fetch('http://localhost:8000/live', {
      method: 'POST',
      body: formData
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const data = await response.json();
    
    // Display annotated image
    if (data.annotated_image) {
      displayAnnotatedImage(data.annotated_image);
    }
    
    // Update UI with detection results
    updateDetectionResults(data.number_plate, data.confidence_rate);
    
    return data;
  } catch (error) {
    console.error('Error processing frame:', error);
    return null;
  }
}

function displayAnnotatedImage(dataUri) {
  const imgElement = document.getElementById('annotatedImage');
  if (imgElement) {
    imgElement.src = dataUri;
  }
}

function updateDetectionResults(plate, confidence) {
  document.getElementById('plateNumber').textContent = plate || 'No plate detected';
  document.getElementById('confidence').textContent = 
    confidence ? `${(confidence * 100).toFixed(1)}%` : '0%';
}

// Continuous processing from webcam
async function startLiveDetection() {
  const video = document.getElementById('videoElement');
  
  // Get user media
  const stream = await navigator.mediaDevices.getUserMedia({ video: true });
  video.srcObject = stream;
  video.play();
  
  // Process frames periodically
  setInterval(async () => {
    if (video.readyState === video.HAVE_ENOUGH_DATA) {
      await processLiveFrame(video);
    }
  }, 1000); // Process every 1 second
}
```

### React Example

```jsx
import React, { useState, useRef, useEffect } from 'react';

function LicensePlateDetector() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const videoRef = useRef(null);
  const canvasRef = useRef(null);

  // Process static image
  const handleImageUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/static', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Process live frame
  const processFrame = async () => {
    if (!videoRef.current || !canvasRef.current) return;

    const video = videoRef.current;
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);

    canvas.toBlob(async (blob) => {
      const formData = new FormData();
      formData.append('frame', blob, 'frame.jpg');

      try {
        const response = await fetch('http://localhost:8000/live', {
          method: 'POST',
          body: formData,
        });

        const data = await response.json();
        setResult(data);
      } catch (error) {
        console.error('Error:', error);
      }
    }, 'image/jpeg', 0.9);
  };

  // Start webcam
  useEffect(() => {
    navigator.mediaDevices.getUserMedia({ video: true })
      .then((stream) => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      })
      .catch((error) => {
        console.error('Error accessing webcam:', error);
      });
  }, []);

  // Process frames periodically
  useEffect(() => {
    const interval = setInterval(processFrame, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div>
      <h1>License Plate Detector</h1>
      
      {/* Static Image Upload */}
      <div>
        <h2>Upload Image</h2>
        <input type="file" accept="image/*" onChange={handleImageUpload} />
      </div>

      {/* Live Video */}
      <div>
        <h2>Live Detection</h2>
        <video ref={videoRef} autoPlay playsInline style={{ display: 'none' }} />
        <canvas ref={canvasRef} style={{ display: 'none' }} />
      </div>

      {/* Results */}
      {result && (
        <div>
          <h2>Detection Results</h2>
          <p>Plate: {result.number_plate || 'Not detected'}</p>
          <p>Confidence: {(result.confidence_rate * 100).toFixed(1)}%</p>
          
          {/* Display annotated image */}
          {result.annotated_image && (
            <div>
              <h3>Annotated Image</h3>
              <img 
                src={result.annotated_image} 
                alt="Annotated license plate"
                style={{ maxWidth: '100%', height: 'auto' }}
              />
            </div>
          )}
        </div>
      )}

      {loading && <p>Processing...</p>}
    </div>
  );
}

export default LicensePlateDetector;
```

### Vue.js Example

```vue
<template>
  <div>
    <h1>License Plate Detector</h1>
    
    <!-- Static Image Upload -->
    <div>
      <input type="file" @change="handleImageUpload" accept="image/*" />
    </div>

    <!-- Live Video -->
    <div>
      <video ref="video" autoplay playsinline style="display: none;"></video>
    </div>

    <!-- Results -->
    <div v-if="result">
      <h2>Detection Results</h2>
      <p>Plate: {{ result.number_plate || 'Not detected' }}</p>
      <p>Confidence: {{ (result.confidence_rate * 100).toFixed(1) }}%</p>
      
      <!-- Display annotated image -->
      <div v-if="result.annotated_image">
        <h3>Annotated Image</h3>
        <img :src="result.annotated_image" alt="Annotated license plate" />
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      result: null,
      loading: false
    };
  },
  mounted() {
    this.startWebcam();
    this.startFrameProcessing();
  },
  methods: {
    async handleImageUpload(event) {
      const file = event.target.files[0];
      if (!file) return;

      this.loading = true;
      const formData = new FormData();
      formData.append('file', file);

      try {
        const response = await fetch('http://localhost:8000/static', {
          method: 'POST',
          body: formData,
        });

        this.result = await response.json();
      } catch (error) {
        console.error('Error:', error);
      } finally {
        this.loading = false;
      }
    },
    async startWebcam() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        this.$refs.video.srcObject = stream;
      } catch (error) {
        console.error('Error accessing webcam:', error);
      }
    },
    async processFrame() {
      const video = this.$refs.video;
      if (!video || video.readyState !== video.HAVE_ENOUGH_DATA) return;

      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0);

      canvas.toBlob(async (blob) => {
        const formData = new FormData();
        formData.append('frame', blob, 'frame.jpg');

        try {
          const response = await fetch('http://localhost:8000/live', {
            method: 'POST',
            body: formData,
          });

          this.result = await response.json();
        } catch (error) {
          console.error('Error:', error);
        }
      }, 'image/jpeg', 0.9);
    },
    startFrameProcessing() {
      setInterval(this.processFrame, 1000);
    }
  }
};
</script>
```

## Handling the Annotated Image

### Direct Display (Recommended)

The `annotated_image` field is already formatted as a data URI, so you can use it directly:

```javascript
// Direct use in img tag
<img src={data.annotated_image} alt="Annotated license plate" />

// Or in CSS
element.style.backgroundImage = `url(${data.annotated_image})`;
```

### Extract Base64 (if needed)

If you need just the base64 string without the data URI prefix:

```javascript
function extractBase64(dataUri) {
  if (!dataUri) return null;
  // Remove "data:image/jpeg;base64," prefix
  return dataUri.split(',')[1];
}

const base64String = extractBase64(data.annotated_image);
```

### Convert to Blob (if needed)

```javascript
function dataUriToBlob(dataUri) {
  if (!dataUri) return null;
  
  const byteString = atob(dataUri.split(',')[1]);
  const mimeString = dataUri.split(',')[0].split(':')[1].split(';')[0];
  const ab = new ArrayBuffer(byteString.length);
  const ia = new Uint8Array(ab);
  
  for (let i = 0; i < byteString.length; i++) {
    ia[i] = byteString.charCodeAt(i);
  }
  
  return new Blob([ab], { type: mimeString });
}

const blob = dataUriToBlob(data.annotated_image);
const url = URL.createObjectURL(blob);
```

## Error Handling

Always check if `annotated_image` is `null` before using it:

```javascript
if (data.annotated_image) {
  // Display the image
  imgElement.src = data.annotated_image;
} else {
  // Handle case where no image is available
  console.log('No annotated image available');
}
```

## Performance Considerations

1. **Frame Rate**: For live detection, process frames at reasonable intervals (1-2 seconds) to avoid overwhelming the server
2. **Image Quality**: The API uses JPEG quality 90. You can adjust frame quality when capturing from video
3. **Caching**: Consider caching annotated images if the same frame is processed multiple times
4. **Error Recovery**: Implement retry logic for failed requests

## CORS Configuration

If you're running the frontend on a different origin, ensure CORS is properly configured in the API (already enabled in the current setup with `allow_origins=["*"]`).

For production, update the CORS configuration in `app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],  # Specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Example Response

```json
{
  "number_plate": "ABC1234",
  "confidence_rate": 0.95,
  "annotated_image": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCdABmX/9k="
}
```

## Testing

You can test the API using curl:

```bash
# Test static image
curl -X POST "http://localhost:8000/static" \
  -F "file=@test_image.jpg" \
  | jq

# Test live frame
curl -X POST "http://localhost:8000/live" \
  -F "frame=@frame.jpg" \
  | jq
```

The response will include the `annotated_image` field with the base64-encoded image.

