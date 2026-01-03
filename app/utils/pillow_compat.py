"""Pillow compatibility module for EasyOCR.

This module applies compatibility fixes for Pillow 10.0.0+ which removed Image.ANTIALIAS.
EasyOCR still uses Image.ANTIALIAS, so we need to provide a compatibility shim.
"""

# Apply Pillow compatibility fix before any PIL imports
try:
    from PIL import Image
    
    # Check if ANTIALIAS exists (Pillow < 10.0.0)
    if not hasattr(Image, 'ANTIALIAS'):
        # Pillow 10.0.0+ compatibility: map ANTIALIAS to LANCZOS
        Image.ANTIALIAS = Image.LANCZOS  # type: ignore
        
        # Also patch Image.Resampling for newer Pillow versions
        if hasattr(Image, 'Resampling'):
            Image.Resampling.ANTIALIAS = Image.Resampling.LANCZOS  # type: ignore
            
except ImportError:
    # PIL not available, will fail when actually used
    pass

