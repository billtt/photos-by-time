#!/usr/bin/env python3
"""
Generate smaller versions of photos for web display.
Resizes images to a maximum width while maintaining aspect ratio.

Usage:
    python resize_photos.py <input_folder> <output_folder> [max_width]

Example:
    python resize_photos.py ../photos ../photos-small 1200

Default max_width is 1200 pixels.
"""

import os
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow library is required.")
    print("Install it with: pip install Pillow")
    sys.exit(1)


def resize_image(input_path: Path, output_path: Path, max_width: int) -> tuple[str, bool, str]:
    """
    Resize a single image to max_width while maintaining aspect ratio.
    Returns (filename, success, message).
    """
    try:
        with Image.open(input_path) as img:
            # Handle EXIF orientation
            try:
                from PIL import ImageOps
                img = ImageOps.exif_transpose(img)
            except Exception:
                pass

            original_width, original_height = img.size

            if original_width <= max_width:
                # Image is already small enough, just copy/convert
                ratio = 1.0
                new_width, new_height = original_width, original_height
            else:
                # Calculate new dimensions
                ratio = max_width / original_width
                new_width = max_width
                new_height = int(original_height * ratio)

            # Resize using high-quality resampling
            if ratio < 1.0:
                resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            else:
                resized = img.copy()

            # Convert to RGB if necessary (for JPEG output)
            if resized.mode in ('RGBA', 'P'):
                resized = resized.convert('RGB')

            # Save as JPEG with good quality
            output_file = output_path.with_suffix('.jpg')
            resized.save(output_file, 'JPEG', quality=85, optimize=True)

            return (
                input_path.name,
                True,
                f"{original_width}x{original_height} -> {new_width}x{new_height}"
            )

    except Exception as e:
        return (input_path.name, False, str(e))


def resize_photos(input_folder: str, output_folder: str, max_width: int = 1200) -> None:
    """Resize all photos in input_folder and save to output_folder."""
    input_path = Path(input_folder)
    output_path = Path(output_folder)

    if not input_path.exists():
        print(f"Error: Input folder '{input_folder}' does not exist.")
        sys.exit(1)

    # Create output folder if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)

    # Supported image extensions
    extensions = {'.jpg', '.jpeg', '.png', '.tiff', '.tif', '.heic', '.heif'}

    # Find all image files
    image_files = [
        f for f in input_path.iterdir()
        if f.is_file() and f.suffix.lower() in extensions
    ]

    if not image_files:
        print(f"No image files found in '{input_folder}'.")
        sys.exit(1)

    print(f"Found {len(image_files)} image(s). Resizing to max width {max_width}px...")
    print()

    success_count = 0
    error_count = 0

    # Process images in parallel for better performance
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {}
        for img_file in image_files:
            # Output filename: same name but .jpg extension
            output_file = output_path / img_file.stem
            future = executor.submit(resize_image, img_file, output_file, max_width)
            futures[future] = img_file.name

        for future in as_completed(futures):
            filename, success, message = future.result()
            if success:
                print(f"  ✓ {filename}: {message}")
                success_count += 1
            else:
                print(f"  ✗ {filename}: {message}")
                error_count += 1

    print()
    print(f"Completed: {success_count} succeeded, {error_count} failed")
    print(f"Output folder: {output_path.absolute()}")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    input_folder = sys.argv[1]
    output_folder = sys.argv[2]
    max_width = int(sys.argv[3]) if len(sys.argv) > 3 else 1200

    resize_photos(input_folder, output_folder, max_width)


if __name__ == '__main__':
    main()
