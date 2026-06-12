# Fashion Palette 🎨

**`fashion_palette`** is a pure-Python library for outfit color harmony analysis — built for the Anthropic × La Maison by Motier hackathon.

Given a set of hex colors from an outfit, it classifies the palette as monochromatic, complementary, triadic, or eclectic, scores its harmony, and suggests an accent color.

## Installation

```bash
pip install -e .[test]   # with test dependencies
# or
pip install -e .          # core only
```

Requires Python 3.11+. No external runtime dependencies — uses only `colorsys` from the standard library.

## Quick Start

```python
from fashion_palette import ColorSwatch, OutfitPalette, analyze

# --- Single color ---
swatch = ColorSwatch("#FF5733")
print(swatch.r, swatch.g, swatch.b)      # 255 87 51
print(swatch.hue, swatch.saturation)     # e.g. 10.59... 1.0
print(swatch.complementary().to_hex())   # complementary color

# --- Palette analysis ---
palette = OutfitPalette([
    ColorSwatch("#FF0000"),
    ColorSwatch("#00FFFF"),
])
print(palette.is_complementary())   # True
print(palette.harmony_score())      # 0.9
print(palette.suggest_accent())     # ColorSwatch('#...')

# --- Convenience function ---
result = analyze(["#FF0000", "#00FFFF"])
print(result["harmony"])            # "complementary"
print(result["score"])              # 0.9
print(result["accent_suggestion"])  # "#..." hex string
print(result["swatches"])           # [ColorSwatch('#FF0000'), ColorSwatch('#00FFFF')]
```

## API Reference

### `ColorSwatch(hex: str)`

Represents a single color.

| Attribute / Method | Description |
|---|---|
| `.r`, `.g`, `.b` | RGB components (0–255 int) |
| `.hue` | Hue in degrees (0–360 float) |
| `.saturation` | Saturation (0.0–1.0 float) |
| `.lightness` | Lightness (0.0–1.0 float) |
| `.to_hex() -> str` | Uppercase hex like `"#FF5733"` |
| `.complementary() -> ColorSwatch` | 180°-opposite color |

### `OutfitPalette(swatches: list[ColorSwatch])`

Analyzes a collection of swatches.

| Method | Description |
|---|---|
| `.is_monochromatic() -> bool` | All hues within 15° of each other |
| `.is_complementary() -> bool` | Exactly 2 swatches, hues ~180° apart (±30°) |
| `.harmony_score() -> float` | 1.0 mono · 0.9 complementary · 0.5 triadic · 0.3 eclectic |
| `.suggest_accent() -> ColorSwatch` | A complementary accent color |

### `analyze(hex_colors: list[str]) -> dict`

Convenience wrapper. Returns:
```python
{
    "swatches": [ColorSwatch, ...],
    "harmony": "monochromatic" | "complementary" | "triadic" | "eclectic",
    "score": float,         # 0.0–1.0
    "accent_suggestion": str,  # hex string
}
```

## Running Tests

```bash
pytest tests/ -v
```

## CI

GitHub Actions runs the full test suite on every push and pull request (`.github/workflows/ci.yml`).
