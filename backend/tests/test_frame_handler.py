"""Unit tests for frame_handler.py."""

import base64
from io import BytesIO

from PIL import Image

from frame_handler import encode_frame_for_gemini, resize_frame, validate_frame


def _make_jpeg_bytes(size=(100, 100), color=(255, 0, 0)) -> bytes:
    img = Image.new("RGB", size, color)
    buf = BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _make_jpeg_b64(size=(100, 100)) -> str:
    return base64.b64encode(_make_jpeg_bytes(size)).decode("ascii")


# --- validate_frame ----------------------------------------------------


def test_validate_frame_accepts_plain_base64_jpeg():
    result = validate_frame(_make_jpeg_b64())
    assert result is not None
    assert result[:2] == b"\xff\xd8"


def test_validate_frame_accepts_data_url_prefix():
    b64 = _make_jpeg_b64()
    result = validate_frame(f"data:image/jpeg;base64,{b64}")
    assert result is not None


def test_validate_frame_rejects_empty_string():
    assert validate_frame("") is None


def test_validate_frame_rejects_none():
    assert validate_frame(None) is None


def test_validate_frame_rejects_invalid_base64():
    assert validate_frame("not valid base64!!!") is None


def test_validate_frame_rejects_valid_base64_that_is_not_jpeg():
    # Valid base64, decodes fine, but the bytes aren't a JPEG (no FFD8 magic).
    not_jpeg = base64.b64encode(b"this is plain text, not an image").decode("ascii")
    assert validate_frame(not_jpeg) is None


def test_validate_frame_rejects_jpeg_magic_bytes_with_corrupt_body():
    # Starts with the right magic bytes but isn't a real, decodable JPEG.
    fake = base64.b64encode(b"\xff\xd8" + b"garbage" * 20).decode("ascii")
    assert validate_frame(fake) is None


def test_validate_frame_rejects_too_short_payload():
    assert validate_frame(base64.b64encode(b"\xff").decode("ascii")) is None


# --- resize_frame --------------------------------------------------------


def test_resize_frame_resizes_to_target_size():
    original = _make_jpeg_bytes(size=(200, 150))
    resized = resize_frame(original, target_size=768)
    img = Image.open(BytesIO(resized))
    assert img.size == (768, 768)


def test_resize_frame_noop_when_already_target_size():
    """When the frame is already the target size, bytes should pass through unchanged
    (no re-encode/quality loss)."""
    original = _make_jpeg_bytes(size=(768, 768))
    result = resize_frame(original, target_size=768)
    assert result == original


def test_resize_frame_respects_custom_target_size():
    original = _make_jpeg_bytes(size=(100, 100))
    resized = resize_frame(original, target_size=512)
    img = Image.open(BytesIO(resized))
    assert img.size == (512, 512)


def test_resize_frame_empty_bytes_returns_empty():
    assert resize_frame(b"") == b""


def test_resize_frame_invalid_image_bytes_returns_original():
    """If the bytes can't be opened as an image, fail safe by returning the input unchanged
    rather than raising (per the function's own error handling)."""
    garbage = b"not an image at all"
    assert resize_frame(garbage) == garbage


# --- encode_frame_for_gemini ---------------------------------------------


def test_encode_frame_for_gemini_roundtrips():
    original = _make_jpeg_bytes()
    encoded = encode_frame_for_gemini(original)
    assert base64.b64decode(encoded) == original


def test_encode_frame_for_gemini_returns_str():
    assert isinstance(encode_frame_for_gemini(_make_jpeg_bytes()), str)
