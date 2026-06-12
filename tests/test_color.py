"""Tests for fashion_palette.color.ColorSwatch."""
import pytest
from fashion_palette import ColorSwatch


def test_hex_parsing_with_hash():
    swatch = ColorSwatch("#FF5733")
    assert swatch.r == 255
    assert swatch.g == 87
    assert swatch.b == 51


def test_hex_parsing_without_hash():
    swatch = ColorSwatch("FF5733")
    assert swatch.r == 255
    assert swatch.g == 87
    assert swatch.b == 51


def test_invalid_hex_raises():
    with pytest.raises(ValueError):
        ColorSwatch("#GGG000")


def test_invalid_hex_too_short():
    with pytest.raises(ValueError):
        ColorSwatch("#FFF")


def test_to_hex_uppercase():
    swatch = ColorSwatch("#ff5733")
    assert swatch.to_hex() == "#FF5733"


def test_rgb_black():
    swatch = ColorSwatch("#000000")
    assert swatch.r == 0
    assert swatch.g == 0
    assert swatch.b == 0


def test_rgb_white():
    swatch = ColorSwatch("#FFFFFF")
    assert swatch.r == 255
    assert swatch.g == 255
    assert swatch.b == 255


def test_hsl_red():
    swatch = ColorSwatch("#FF0000")
    assert abs(swatch.hue - 0.0) < 1.0
    assert abs(swatch.saturation - 1.0) < 0.01
    assert abs(swatch.lightness - 0.5) < 0.01


def test_hsl_blue():
    swatch = ColorSwatch("#0000FF")
    assert abs(swatch.hue - 240.0) < 1.0
    assert abs(swatch.saturation - 1.0) < 0.01
    assert abs(swatch.lightness - 0.5) < 0.01


def test_complementary_of_red():
    red = ColorSwatch("#FF0000")
    comp = red.complementary()
    # Complementary of red (hue=0) should be cyan (hue=180)
    assert abs(comp.hue - 180.0) < 5.0


def test_complementary_roundtrip():
    swatch = ColorSwatch("#3366AA")
    comp = swatch.complementary()
    comp2 = comp.complementary()
    # Double complementary should be close to original
    assert abs(swatch.hue - comp2.hue) < 2.0


def test_equality():
    a = ColorSwatch("#AABBCC")
    b = ColorSwatch("#AABBCC")
    assert a == b


def test_inequality():
    a = ColorSwatch("#AABBCC")
    b = ColorSwatch("#112233")
    assert a != b


def test_repr():
    swatch = ColorSwatch("#FF0000")
    assert "FF0000" in repr(swatch)
