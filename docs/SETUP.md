# Setup Guide

## Prerequisites

Before setting up the Malaysia License Plate OCR API, ensure you have:

- **Python 3.8 or higher** installed
- **pip** package manager
- **Internet connection** (for downloading dependencies and EasyOCR models)

## Quick Setup (Automated)

The easiest way to set up the project is using the provided setup scripts. Choose the appropriate script for your operating system:

### macOS / Linux (Unix-like Systems)

**Option 1: General setup script (auto-detects OS)**
```bash
cd /path/to/Suhailah_FYP
./setup.sh
```

**Option 2: Unix-specific script**
```bash
cd /path/to/Suhailah_FYP
./setup-unix.sh
```

### Windows

**Option 1: PowerShell (Recommended)**
```powershell
cd C:\path\to\Suhailah_FYP
.\setup-windows.ps1
```

**Option 2: Command Prompt (Batch)**
```cmd
cd C:\path\to\Suhailah_FYP
setup-windows.bat
```

**Note**: If you encounter an execution policy error in PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### What the scripts do:
- ✅ Check if Python 3.8+ is installed
- ✅ Check if venv module is available (install if needed)
- ✅ Create a virtual environment named `fyp`
- ✅ Upgrade pip to the latest version
- ✅ Check and install system dependencies (libheif for HEIC support on macOS/Linux)
- ✅ Install all dependencies from `requirements.txt`

### After the script completes:

**macOS/Linux:**
```bash
source fyp/bin/activate
python run.py
```

**Windows (PowerShell):**
```powershell
.\fyp\Scripts\Activate.ps1
python run.py
```

**Windows (Command Prompt):**
```cmd
fyp\Scripts\activate.bat
python run.py
```

## Manual Step-by-Step Installation

If you prefer to set up manually or the automated script doesn't work:

### 1. Navigate to Project Directory

```bash
cd /path/to/Suhailah_FYP
```

### 2. Create Virtual Environment (Recommended)

Creating a virtual environment isolates project dependencies:

**On macOS/Linux:**
```bash
python3 -m venv fyp
source fyp/bin/activate
```

**On Windows:**
```bash
python -m venv fyp
fyp\Scripts\activate
```

**Note**: The virtual environment is named `fyp` to match the automated setup script.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: This will install:
- FastAPI and Uvicorn (web framework)
- OpenCV (image processing)
- EasyOCR (OCR engine)
- NumPy, Pillow (image utilities)
- PyHEIF (HEIC format support)
- Other dependencies

### 4. First Run - Model Download

On the first run, EasyOCR will automatically download model files. This may take:
- **5-10 minutes** depending on your internet connection
- **~500MB** of disk space

The models will be cached for future use.

### 5. Verify Installation

Run the application:

```bash
python run.py
```

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 6. Test the API

Open your browser and navigate to:
- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Troubleshooting

### Issue: ModuleNotFoundError

**Solution**: Ensure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: EasyOCR Model Download Fails

**Solution**: 
- Check internet connection
- EasyOCR models are downloaded to `~/.EasyOCR/model/` by default
- You can manually download models if needed

### Issue: OpenCV Installation Fails

**Solution**: 
- On macOS: `brew install opencv` (if using Homebrew)
- On Linux: `sudo apt-get install python3-opencv` (Ubuntu/Debian)
- Or use: `pip install opencv-python-headless` (lighter version)

### Issue: HEIC Format Not Supported

**Solution**: 
- Ensure `pyheif` is installed: `pip install pyheif`
- On macOS, you may need: `brew install libheif`
- On Linux: `sudo apt-get install libheif-dev`

### Issue: Port Already in Use

**Solution**: 
- Change port in `run.py`: `uvicorn.run(..., port=8001)`
- Or kill the process using port 8000:
  ```bash
  # Find process
  lsof -i :8000
  # Kill process (replace PID)
  kill -9 <PID>
  ```

## System Requirements

### Minimum Requirements
- **RAM**: 2GB
- **Disk Space**: 1GB (including models)
- **CPU**: Any modern processor

### Recommended Requirements
- **RAM**: 4GB or more
- **Disk Space**: 2GB
- **CPU**: Multi-core processor
- **GPU**: Optional (for faster EasyOCR processing)

## Production Deployment

For production deployment, consider:

1. **Use a production ASGI server**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
   ```

2. **Use a reverse proxy** (Nginx, Apache):
   - Configure SSL/TLS
   - Set up load balancing

3. **Environment variables**:
   - Set `PYTHONPATH` if needed
   - Configure logging

4. **Process manager** (PM2, Supervisor):
   - Auto-restart on failure
   - Log management

## Next Steps

After setup:
1. Read the [API Documentation](README.md)
2. Check the [Laravel Integration Guide](LARAVEL_INTEGRATION.md)
3. Test with sample images
4. Integrate with your application

## Getting Help

If you encounter issues:
1. Check the error messages carefully
2. Verify all dependencies are installed
3. Ensure Python version is 3.8+
4. Check the documentation in the `docs/` folder

