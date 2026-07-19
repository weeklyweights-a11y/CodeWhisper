"""Unit tests for utils/coordinates.py."""

from utils.coordinates import map_coordinates


def test_origin_maps_to_origin():
    assert map_coordinates(0, 0, 1920, 1080) == (0, 0)


def test_center_of_square_frame_maps_to_center_of_screen():
    # 384 is the center of a 768x768 frame.
    assert map_coordinates(384, 384, 1920, 1080) == (960, 540)


def test_scales_up_for_larger_screen():
    real_x, real_y = map_coordinates(100, 100, 1920, 1080)
    assert real_x == int(100 * 1920 / 768)
    assert real_y == int(100 * 1080 / 768)


def test_scales_down_for_smaller_screen():
    real_x, real_y = map_coordinates(700, 700, 800, 600)
    assert real_x == int(700 * 800 / 768)
    assert real_y == int(700 * 600 / 768)


def test_custom_frame_size():
    # A 512x512 frame instead of the default 768x768.
    real_x, real_y = map_coordinates(256, 256, 1920, 1080, frame_size=512)
    assert (real_x, real_y) == (960, 540)


def test_non_square_screen_scales_axes_independently():
    """Width and height must scale independently for non-square (the common case) screens."""
    real_x, real_y = map_coordinates(768, 768, 3440, 1440)
    assert real_x == 3440
    assert real_y == 1440


def test_returns_int_not_float():
    real_x, real_y = map_coordinates(123, 456, 1920, 1080)
    assert isinstance(real_x, int)
    assert isinstance(real_y, int)


def test_frame_edge_maps_to_screen_edge():
    """frame_x/y at the frame boundary should map to (approximately) the screen boundary."""
    real_x, real_y = map_coordinates(768, 768, 1920, 1080)
    assert real_x == 1920
    assert real_y == 1080
