"""ColorSwatch: represents a single color in a fashion palette."""
import colorsys


class ColorSwatch:
    """A color swatch parsed from a hex color string."""

    def __init__(self, hex: str) -> None:
        hex = hex.strip()
        if hex.startswith("#"):
            hex = hex[1:]
        if len(hex) != 6:
            raise ValueError(f"Invalid hex color: #{hex}")
        self._r = int(hex[0:2], 16)
        self._g = int(hex[2:4], 16)
        self._b = int(hex[4:6], 16)

        # Compute HSL via colorsys (which works in [0,1] range)
        r_f = self._r / 255.0
        g_f = self._g / 255.0
        b_f = self._b / 255.0
        h, l, s = colorsys.rgb_to_hls(r_f, g_f, b_f)
        self._hue = h * 360.0          # 0–360 degrees
        self._saturation = s           # 0.0–1.0
        self._lightness = l            # 0.0–1.0

    # --- primary channel properties ---

    @property
    def r(self) -> int:
        return self._r

    @property
    def g(self) -> int:
        return self._g

    @property
    def b(self) -> int:
        return self._b

    # --- HSL properties ---

    @property
    def hue(self) -> float:
        """Hue in degrees, 0–360."""
        return self._hue

    @property
    def saturation(self) -> float:
        """Saturation, 0.0–1.0."""
        return self._saturation

    @property
    def lightness(self) -> float:
        """Lightness, 0.0–1.0."""
        return self._lightness

    # --- conversion helpers ---

    def to_hex(self) -> str:
        """Return uppercase hex string like '#FF5733'."""
        return f"#{self._r:02X}{self._g:02X}{self._b:02X}"

    def complementary(self) -> "ColorSwatch":
        """Return the complementary color (hue + 180°)."""
        comp_hue = (self._hue + 180.0) % 360.0
        h_f = comp_hue / 360.0
        r_f, g_f, b_f = colorsys.hls_to_rgb(h_f, self._lightness, self._saturation)
        r = round(r_f * 255)
        g = round(g_f * 255)
        b = round(b_f * 255)
        return ColorSwatch(f"#{r:02X}{g:02X}{b:02X}")

    def __repr__(self) -> str:
        return f"ColorSwatch({self.to_hex()!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ColorSwatch):
            return NotImplemented
        return self._r == other._r and self._g == other._g and self._b == other._b
