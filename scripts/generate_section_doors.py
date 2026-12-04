"""Generate one-shot opening piston-door SVGs for each profile section heading."""

from pathlib import Path
import html

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

SECTIONS = [
    ("door-profile.svg", "01 // PLAYER PROFILE", "#00F0FF", "#22C55E", "0.1s"),
    ("door-projects.svg", "02 // FLAGSHIP BUILDS", "#38BDF8", "#00F0FF", "0.35s"),
    ("door-skills.svg", "03 // INVENTORY & SKILL TREE", "#818CF8", "#00F0FF", "0.6s"),
    ("door-advancements.svg", "04 // ADVANCEMENTS", "#FACC15", "#22C55E", "0.85s"),
    ("door-telemetry.svg", "05 // SERVER TELEMETRY & GRIND", "#22C55E", "#38BDF8", "1.1s"),
    ("door-uplink.svg", "06 // UPLINK & CONNECT", "#00F0FF", "#A855F7", "1.35s"),
]


def build_door_svg(title: str, primary: str, secondary: str, begin: str) -> str:
    """Return an 880x60 piston-door SVG that opens once smoothly and stays open."""
    safe_title = html.escape(title)
    panel_w = max(270, len(title) * 11 + 64)
    panel_x = (880 - panel_w) / 2.0
    dot_x = panel_x + 18
    text_x = 440 + 6

    return f"""<svg width="880" height="60" viewBox="0 0 880 60" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="beam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{primary}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{primary}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{secondary}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="gateClip">
      <rect x="0" y="6" width="880" height="48" rx="10"/>
    </clipPath>
  </defs>

  <g clip-path="url(#gateClip)">
    <!-- Track & Subtle Energy Beam -->
    <rect x="0" y="6" width="880" height="48" fill="#040711"/>
    <line x1="20" y1="30" x2="860" y2="30" stroke="url(#beam)" stroke-width="2.2">
      <animate attributeName="opacity" values="0.55;1;0.55" dur="3.5s" repeatCount="indefinite"/>
    </line>

    <!-- Revealed Section Heading Plaque (opens once & stays visible) -->
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.9s" begin="{begin}" fill="freeze"/>
      <rect x="{panel_x:.1f}" y="12" width="{panel_w:.1f}" height="36" rx="8" fill="#081124" stroke="{primary}" stroke-width="1.4"/>
      <circle cx="{dot_x:.1f}" cy="30" r="4.5" fill="{secondary}"/>
      <text x="{text_x}" y="35" text-anchor="middle" fill="#F8FAFC" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="14.5" font-weight="800" letter-spacing="1.4">
        {safe_title}
      </text>
    </g>

    <!-- Left Piston Door (slides open once & freezes open) -->
    <g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-350 0" dur="1.1s" begin="{begin}" calcMode="spline" keyTimes="0;1" keySplines="0.22 1 0.36 1" fill="freeze"/>
      <rect x="0" y="6" width="439" height="48" fill="#0B1324" stroke="#1E293B" stroke-width="1.2"/>
      <rect x="424" y="11" width="11" height="9" rx="1" fill="{primary}" fill-opacity="0.8"/>
      <rect x="424" y="25.5" width="11" height="9" rx="1" fill="{secondary}" fill-opacity="0.8"/>
      <rect x="424" y="40" width="11" height="9" rx="1" fill="{primary}" fill-opacity="0.8"/>
      <line x1="24" y1="30" x2="408" y2="30" stroke="#1E3A5F" stroke-width="1.5" stroke-dasharray="6 6"/>
    </g>

    <!-- Right Piston Door (slides open once & freezes open) -->
    <g>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="350 0" dur="1.1s" begin="{begin}" calcMode="spline" keyTimes="0;1" keySplines="0.22 1 0.36 1" fill="freeze"/>
      <rect x="441" y="6" width="439" height="48" fill="#0B1324" stroke="#1E293B" stroke-width="1.2"/>
      <rect x="445" y="11" width="11" height="9" rx="1" fill="{primary}" fill-opacity="0.8"/>
      <rect x="445" y="25.5" width="11" height="9" rx="1" fill="{secondary}" fill-opacity="0.8"/>
      <rect x="445" y="40" width="11" height="9" rx="1" fill="{primary}" fill-opacity="0.8"/>
      <line x1="472" y1="30" x2="856" y2="30" stroke="#1E3A5F" stroke-width="1.5" stroke-dasharray="6 6"/>
    </g>
  </g>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, title, primary, secondary, begin in SECTIONS:
        out = ASSETS_DIR / filename
        out.write_text(build_door_svg(title, primary, secondary, begin), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
