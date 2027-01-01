from io import BytesIO
from pathlib import Path

import pygame

from config import TILE_SIZE


def _require_asset(path: str | Path, asset_type: str) -> Path:
    asset_path = Path(path)
    if not asset_path.is_file():
        raise FileNotFoundError(f"{asset_type} asset not found: {asset_path}")
    return asset_path


def load_image(path: str | Path) -> pygame.Surface:
    """Load an image while dropping malformed embedded PNG iCCP profiles."""
    asset_path = _require_asset(path, "Image")
    image_data = asset_path.read_bytes()

    signature = b"\x89PNG\r\n\x1a\n"
    if not image_data.startswith(signature):
        return pygame.image.load(str(asset_path))

    cleaned_data = bytearray(signature)
    offset = len(signature)
    has_iccp = False
    found_end = False

    while offset < len(image_data):
        if offset + 8 > len(image_data):
            raise ValueError(f"Malformed PNG file: {asset_path}")

        chunk_size = int.from_bytes(image_data[offset : offset + 4], "big")
        chunk_type = image_data[offset + 4 : offset + 8]
        chunk_end = offset + chunk_size + 12
        if chunk_end > len(image_data):
            raise ValueError(f"Malformed PNG file: {asset_path}")

        if chunk_type == b"iCCP":
            has_iccp = True
        else:
            cleaned_data.extend(image_data[offset:chunk_end])

        offset = chunk_end
        if chunk_type == b"IEND":
            cleaned_data.extend(image_data[offset:])
            found_end = True
            break

    if not found_end:
        raise ValueError(f"Malformed PNG file: {asset_path}")
    if has_iccp:
        return pygame.image.load(BytesIO(cleaned_data), str(asset_path))
    return pygame.image.load(str(asset_path))


def load_scaled(
    path: str | Path, size: tuple[int, int] = (TILE_SIZE, TILE_SIZE)
) -> pygame.Surface:
    image = load_image(path).convert_alpha()
    return pygame.transform.scale(image, size)


def load_sound(path: str | Path) -> pygame.mixer.Sound:
    asset_path = _require_asset(path, "Sound")
    return pygame.mixer.Sound(str(asset_path))


def load_music(path: str | Path) -> None:
    asset_path = _require_asset(path, "Music")
    pygame.mixer.music.load(str(asset_path))