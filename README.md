# Marathon Event Photos Viewer

A static web viewer for browsing event photos by time.

## Project Structure

```
photos-by-time/
├── index.html          # Main web page
├── styles.css          # Styles
├── app.js              # JavaScript application
├── photos.json         # Generated photo metadata (created by script)
├── photos/             # High-resolution photos (place your photos here)
├── photos-small/       # Resized photos for web display (generated)
└── scripts/
    ├── extract_metadata.py  # Extract photo timestamps
    └── resize_photos.py     # Generate smaller versions
```

## Setup Instructions

### 1. Install Dependencies

The Python scripts require the Pillow library:

```bash
pip install Pillow
```

### 2. Add Your Photos

Place all high-resolution photos in the `photos/` folder.

### 3. Generate Smaller Photos

Run the resize script to create web-optimized versions:

```bash
cd scripts
python resize_photos.py ../photos ../photos-small 1200
```

This creates 1200px wide versions of all photos in `photos-small/`.

### 4. Extract Photo Metadata

Run the metadata extraction script:

```bash
python extract_metadata.py ../photos ../photos.json
```

This creates `photos.json` with capture times for all photos.

### 5. View the Photos

Open `index.html` in a web browser. For local development, use a local server:

```bash
# Python 3
python -m http.server 8000

# Then open http://localhost:8000
```

## Usage

- **Slider**: Drag to quickly navigate through photos by time
- **Navigation buttons**: Move 1 or 5 photos at a time
- **Click photo**: Opens full-resolution version in new tab
- **Keyboard shortcuts**:
  - `←` / `→`: Previous/next photo
  - `Shift + ←` / `Shift + →`: Jump 5 photos
  - `Home` / `End`: Go to first/last photo

## Script Options

### resize_photos.py

```bash
python resize_photos.py <input_folder> <output_folder> [max_width]
```

- `input_folder`: Folder containing original photos
- `output_folder`: Where to save resized photos
- `max_width`: Maximum width in pixels (default: 1200)

### extract_metadata.py

```bash
python extract_metadata.py <photos_folder> <output_json>
```

- `photos_folder`: Folder containing photos
- `output_json`: Output JSON file path

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- TIFF (.tiff, .tif)
- HEIC/HEIF (.heic, .heif)
