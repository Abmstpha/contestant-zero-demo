"""OutfitPalette: color harmony analysis for fashion outfits."""
import colorsys
from typing import List

from .color import ColorSwatch


def _hue_diff(h1: float, h2: float) -> float:
    """Smallest angular difference between two hues (0–360)."""
    diff = abs(h1 - h2) % 360.0
    return min(diff, 360.0 - diff)


class OutfitPalette:
    """A collection of ColorSwatches representing an outfit."""

    def __init__(self, swatches: List[ColorSwatch]) -> None:
        if not swatches:
            raise ValueError("OutfitPalette requires at least one swatch.")
        self.swatches = list(swatches)

    def is_monochromatic(self) -> bool:
        """True if all swatches share a hue within 15 degrees of each other."""
        if len(self.swatches) == 1:
            return True
        hues = [s.hue for s in self.swatches]
        base = hues[0]
        return all(_hue_diff(h, base) <= 15.0 for h in hues[1:])

    def is_complementary(self) -> bool:
        """True if there are exactly 2 swatches with hues ~180° apart (within 30°)."""
        if len(self.swatches) != 2:
            return False
        diff = _hue_diff(self.swatches[0].hue, self.swatches[1].hue)
        return abs(diff - 180.0) <= 30.0

    def _is_triadic(self) -> bool:
        """True if there are exactly 3 swatches with hues ~120° apart."""
        if len(self.swatches) != 3:
            return False
        hues = sorted(s.hue for s in self.swatches)
        gaps = [
            _hue_diff(hues[0], hues[1]),
            _hue_diff(hues[1], hues[2]),
            _hue_diff(hues[0], hues[2]),
        ]
        return all(abs(g - 120.0) <= 30.0 for g in gaps)

    def harmony_score(self) -> float:
        """Return a harmony score from 0.0 to 1.0."""
        if self.is_monochromatic():
            return 1.0
        if self.is_complementary():
            return 0.9
        if self._is_triadic():
            return 0.5
        return 0.3

    def suggest_accent(self) -> ColorSwatch:
        """Return a ColorSwatch that would complement this palette."""
        avg_hue = sum(s.hue for s in self.swatches) / len(self.swatches)
        accent_hue = (avg_hue + 180.0) % 360.0
        h_f = accent_hue / 360.0
        r_f, g_f, b_f = colorsys.hls_to_rgb(h_f, 0.5, 0.7)
        r = round(r_f * 255)
        g = round(g_f * 255)
        b = round(b_f * 255)
        return ColorSwatch(f"#{r:02X}{g:02X}{b:02X}")

    def __repr__(self) -> str:
        return f"OutfitPalette({self.swatches!r})"


def analyze(hex_colors: List[str]) -> dict:
    """Analyze a list of hex color strings and return harmony information.

    Args:
        hex_colors: List of hex color strings like ["#FF5733", "#3380FF"].

    Returns:
        Dict with keys:
            - "swatches": list of ColorSwatch objects
            - "harmony": one of "monochromatic", "complementary", "triadic", "eclectic"
            - "score": float harmony score 0.0–1.0
            - "accent_suggestion": hex string of suggested accent color
    """
    swatches = [ColorSwatch(h) for h in hex_colors]
    palette = OutfitPalette(swatches)

    if palette.is_monochromatic():
        harmony = "monochromatic"
    elif palette.is_complementary():
        harmony = "complementary"
    elif palette._is_triadic():
        harmony = "triadic"
    else:
        harmony = "eclectic"

    return {
        "swatches": swatches,
        "harmony": harmony,
        "score": palette.harmony_score(),
        "accent_suggestion": palette.suggest_accent().to_hex(),
    }
