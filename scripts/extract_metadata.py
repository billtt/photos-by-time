#!/usr/bin/env python3
"""
Extract photo metadata (capture time) from high-resolution photos
and save to a JSON config file for the web viewer.

Usage:
    python extract_metadata.py <photos_folder> <output_json> [time_offset]

Arguments:
    photos_folder  - Folder containing the photos
    output_json    - Output JSON file path
    time_offset    - Optional time offset to add to camera time
                     Format: [+/-]HH:MM:SS or [+/-]<seconds>
                     Examples: +01:30:00, -00:15:30, +3600, -900

Example:
    python extract_metadata.py ../photos ../photos.json
    python extract_metadata.py ../photos ../photos.json +01:30:00
    python extract_metadata.py ../photos ../photos.json -900
"""

import os
import re
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path

try:
    from PIL import Image
    from PIL.ExifTags import TAGS
except ImportError:
    print("Error: Pillow library is required.")
    print("Install it with: pip install Pillow")
    sys.exit(1)


def get_exif_datetime(image_path: str) -> datetime | None:
    """Extract the capture datetime from an image's EXIF data."""
    try:
        with Image.open(image_path) as img:
            exif_data = img._getexif()
            if exif_data is None:
                return None

            # Look for DateTimeOriginal (36867) or DateTime (306)
            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, tag_id)
                if tag_name == 'DateTimeOriginal':
                    return datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
                elif tag_name == 'DateTime' and 'DateTimeOriginal' not in [TAGS.get(t, t) for t in exif_data.keys()]:
                    return datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
    except Exception as e:
        print(f"Warning: Could not read EXIF from {image_path}: {e}")
    return None


def parse_time_offset(offset_str: str) -> timedelta:
    """
    Parse a time offset string into a timedelta.
    Accepts formats: [+/-]HH:MM:SS or [+/-]<seconds>
    """
    if not offset_str:
        return timedelta(0)

    # Determine sign
    sign = 1
    if offset_str.startswith('+'):
        offset_str = offset_str[1:]
    elif offset_str.startswith('-'):
        sign = -1
        offset_str = offset_str[1:]

    # Try HH:MM:SS format
    match = re.match(r'^(\d{1,2}):(\d{2}):(\d{2})$', offset_str)
    if match:
        hours, minutes, seconds = map(int, match.groups())
        return sign * timedelta(hours=hours, minutes=minutes, seconds=seconds)

    # Try seconds format
    try:
        seconds = int(offset_str)
        return sign * timedelta(seconds=seconds)
    except ValueError:
        pass

    raise ValueError(
        f"Invalid time offset format: '{offset_str}'. "
        "Use [+/-]HH:MM:SS or [+/-]<seconds>"
    )


def extract_metadata(photos_folder: str, output_json: str, time_offset: timedelta = None) -> None:
    """Extract metadata from all photos and save to JSON."""
    if time_offset is None:
        time_offset = timedelta(0)

    photos_path = Path(photos_folder)

    if not photos_path.exists():
        print(f"Error: Folder '{photos_folder}' does not exist.")
        sys.exit(1)

    # Supported image extensions
    extensions = {'.jpg', '.jpeg', '.png', '.tiff', '.tif', '.heic', '.heif'}

    # Find all image files
    image_files = [
        f for f in photos_path.iterdir()
        if f.is_file() and f.suffix.lower() in extensions
    ]

    if not image_files:
        print(f"No image files found in '{photos_folder}'.")
        sys.exit(1)

    print(f"Found {len(image_files)} image(s). Extracting metadata...")

    photos_data = []

    for img_file in image_files:
        filename = img_file.name
        capture_time = get_exif_datetime(str(img_file))

        if capture_time is None:
            # Fall back to file modification time
            mtime = img_file.stat().st_mtime
            capture_time = datetime.fromtimestamp(mtime)
            print(f"  {filename}: Using file modification time (no EXIF)")
        else:
            # Apply time offset
            capture_time = capture_time + time_offset
            print(f"  {filename}: {capture_time.isoformat()}")

        photos_data.append({
            'filename': filename,
            'timestamp': capture_time.isoformat(),
            'time': capture_time.strftime('%H:%M:%S'),
            'date': capture_time.strftime('%Y-%m-%d')
        })

    # Sort by timestamp
    photos_data.sort(key=lambda x: x['timestamp'])

    # Add index for easier navigation
    for i, photo in enumerate(photos_data):
        photo['index'] = i

    # Calculate time range for slider
    if photos_data:
        start_time = photos_data[0]['timestamp']
        end_time = photos_data[-1]['timestamp']
    else:
        start_time = end_time = None

    output_data = {
        'totalPhotos': len(photos_data),
        'startTime': start_time,
        'endTime': end_time,
        'photos': photos_data
    }

    # Write to JSON file
    output_path = Path(output_json)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    print(f"\nMetadata saved to '{output_json}'")
    print(f"Total photos: {len(photos_data)}")
    if start_time and end_time:
        print(f"Time range: {start_time} to {end_time}")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    photos_folder = sys.argv[1]
    output_json = sys.argv[2]

    # Parse optional time offset
    time_offset = timedelta(0)
    if len(sys.argv) >= 4:
        try:
            time_offset = parse_time_offset(sys.argv[3])
            print(f"Applying time offset: {time_offset}")
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)

    extract_metadata(photos_folder, output_json, time_offset)


if __name__ == '__main__':
    main()
