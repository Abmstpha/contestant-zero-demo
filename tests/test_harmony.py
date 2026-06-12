"""Tests for OutfitPalette and analyze."""
import pytest
from fashion_palette import ColorSwatch, OutfitPalette, analyze


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_hue_swatch(hue_deg: float, sat: float = 0.8, lit: float = 0.5) -> ColorSwatch:
    """Create a ColorSwatch from an HSL triplet."""
    import colorsys
    r_f, g_f, b_f = colorsys.hls_to_rgb(hue_deg / 360.0, lit, sat)
    r = round(r_f * 255)
    g = round(g_f * 255)
    b = round(b_f * 255)
    return ColorSwatch(f"#{r:02X}{g:02X}{b:02X}")


# ---------------------------------------------------------------------------
# OutfitPalette construction
# ---------------------------------------------------------------------------

class TestOutfitPaletteConstruction:
    def test_empty_raises(self):
        with pytest.raises(ValueError):
            OutfitPalette([])

    def test_single_swatch(self):
        p = OutfitPalette([ColorSwatch("#FF0000")])
        assert len(p.swatches) == 1

    def test_stores_swatches(self):
        swatches = [ColorSwatch("#FF0000"), ColorSwatch("#00FF00")]
        p = OutfitPalette(swatches)
        assert p.swatches == swatches


# ---------------------------------------------------------------------------
# is_monochromatic
# ---------------------------------------------------------------------------

class TestIsMonochromatic:
    def test_single_swatch_is_mono(self):
        p = OutfitPalette([make_hue_swatch(30.0)])
        assert p.is_monochromatic() is True

    def test_two_close_hues_mono(self):
        p = OutfitPalette([make_hue_swatch(30.0), make_hue_swatch(40.0)])
        assert p.is_monochromatic() is True

    def test_two_far_hues_not_mono(self):
        p = OutfitPalette([make_hue_swatch(0.0), make_hue_swatch(180.0)])
        assert p.is_monochromatic() is False

    def test_three_close_hues_mono(self):
        p = OutfitPalette([
            make_hue_swatch(10.0),
            make_hue_swatch(18.0),
            make_hue_swatch(22.0),
        ])
        assert p.is_monochromatic() is True

    def test_boundary_exactly_15_is_mono(self):
        p = OutfitPalette([make_hue_swatch(0.0), make_hue_swatch(15.0)])
        assert p.is_monochromatic() is True

    def test_boundary_over_15_not_mono(self):
        p = OutfitPalette([make_hue_swatch(0.0), make_hue_swatch(16.0)])
        assert p.is_monochromatic() is False


# ---------------------------------------------------------------------------
# is_complementary
# ---------------------------------------------------------------------------

class TestIsComplementary:
    def test_exactly_180_is_complementary(self):
        p = OutfitPalette([make_hue_swatch(0.0), make_hue_swatch(180.0)])
        assert p.is_complementary() is True

    def test_within_30_of_180_is_complementary(self):
        p = OutfitPalette([make_hue_swatch(0.0), make_hue_swatch(155.0)])
        # diff = 155, |155 - 180| = 25 <= 30 → complementary
        assert p.is_complementary() is True

    def test_three_swatches_not_complementary(self):
        p = OutfitPalette([
            make_hue_swatch(0.0), make_hue_swatch(180.0), make_hue_swatch(90.0)
        ])
        assert p.is_complementary() is False

    def test_one_swatch_not_complementary(self):
        p = OutfitPalette([make_hue_swatch(0.0)])
        assert p.is_complementary() is False

    def test_close_hues_not_complementary(self):
        p = OutfitPalette([make_hue_swatch(10.0), make_hue_swatch(20.0)])
        assert p.is_complementary() is False


# ---------------------------------------------------------------------------
# harmony_score
# ---------------------------------------------------------------------------

class TestHarmonyScore:
    def test_monochromatic_score_is_1(self):
        p = OutfitPalette([make_hue_swatch(30.0), make_hue_swatch(35.0)])
        assert p.harmony_score() == 1.0

    def test_complementary_score_is_09(self):
        p = OutfitPalette([make_hue_swatch(0.0), make_hue_swatch(180.0)])
        assert p.harmony_score() == 0.9

    def test_triadic_score_is_05(self):
        # Hues at 0°, 120°, 240°
        p = OutfitPalette([
            make_hue_swatch(0.0),
            make_hue_swatch(120.0),
            make_hue_swatch(240.0),
        ])
        assert p.harmony_score() == 0.5

    def test_eclectic_score_is_03(self):
        p = OutfitPalette([
            make_hue_swatch(0.0),
            make_hue_swatch(60.0),
            make_hue_swatch(170.0),
            make_hue_swatch(300.0),
        ])
        assert p.harmony_score() == 0.3

    def test_score_range(self):
        for hue in [0, 45, 90, 135, 180, 225, 270, 315]:
            p = OutfitPalette([make_hue_swatch(float(hue))])
            score = p.harmony_score()
            assert 0.0 <= score <= 1.0


# ---------------------------------------------------------------------------
# suggest_accent
# ---------------------------------------------------------------------------

class TestSuggestAccent:
    def test_returns_color_swatch(self):
        p = OutfitPalette([ColorSwatch("#FF0000")])
        accent = p.suggest_accent()
        assert isinstance(accent, ColorSwatch)

    def test_accent_hue_roughly_opposite(self):
        # Red palette (hue ~0°) → accent should be ~180° (cyan-ish)
        p = OutfitPalette([make_hue_swatch(0.0)])
        accent = p.suggest_accent()
        diff = abs(accent.hue - 180.0)
        assert diff < 10.0, f"Expected ~180° accent hue, got {accent.hue}"

    def test_accent_saturation_reasonable(self):
        p = OutfitPalette([ColorSwatch("#3498DB")])
        accent = p.suggest_accent()
        assert 0.4 <= accent.saturation <= 0.9

    def test_accent_lightness_reasonable(self):
        p = OutfitPalette([ColorSwatch("#3498DB")])
        accent = p.suggest_accent()
        assert 0.3 <= accent.lightness <= 0.7


# ---------------------------------------------------------------------------
# analyze (module-level function)
# ---------------------------------------------------------------------------

class TestAnalyze:
    def test_returns_dict_with_expected_keys(self):
        result = analyze(["#FF0000", "#00FF00"])
        assert set(result.keys()) == {"swatches", "harmony", "score", "accent_suggestion"}

    def test_swatches_are_color_swatches(self):
        result = analyze(["#FF0000"])
        assert all(isinstance(s, ColorSwatch) for s in result["swatches"])

    def test_swatches_count_matches_input(self):
        result = analyze(["#FF0000", "#00FF00", "#0000FF"])
        assert len(result["swatches"]) == 3

    def test_monochromatic_harmony(self):
        result = analyze(["#FF0000", "#FF1100"])  # very close hues
        assert result["harmony"] == "monochromatic"
        assert result["score"] == 1.0

    def test_complementary_harmony(self):
        # Red (#FF0000, hue~0°) and cyan (#00FFFF, hue~180°)
        result = analyze(["#FF0000", "#00FFFF"])
        assert result["harmony"] == "complementary"
        assert result["score"] == 0.9

    def test_triadic_harmony(self):
        result = analyze([
            make_hue_swatch(0.0).to_hex(),
            make_hue_swatch(120.0).to_hex(),
            make_hue_swatch(240.0).to_hex(),
        ])
        assert result["harmony"] == "triadic"
        assert result["score"] == 0.5

    def test_eclectic_harmony(self):
        result = analyze([
            make_hue_swatch(0.0).to_hex(),
            make_hue_swatch(60.0).to_hex(),
            make_hue_swatch(170.0).to_hex(),
            make_hue_swatch(300.0).to_hex(),
        ])
        assert result["harmony"] == "eclectic"
        assert result["score"] == 0.3

    def test_accent_suggestion_is_hex_string(self):
        result = analyze(["#FF5733"])
        accent = result["accent_suggestion"]
        assert isinstance(accent, str)
        assert accent.startswith("#")
        assert len(accent) == 7

    def test_score_is_float(self):
        result = analyze(["#3498DB", "#E74C3C"])
        assert isinstance(result["score"], float)

    def test_harmony_is_valid_category(self):
        valid = {"monochromatic", "complementary", "triadic", "eclectic"}
        result = analyze(["#3498DB", "#E74C3C"])
        assert result["harmony"] in valid
