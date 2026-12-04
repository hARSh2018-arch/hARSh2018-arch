"""Generate a high-tech dark HUD SVG summarizing GitHub profile telemetry."""

import html
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import requests

USERNAME = os.environ.get("GITHUB_USERNAME", "hARSh2018-arch")
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "github-telemetry.svg"

LANG_COLORS: Dict[str, str] = {
    "Python": "#00F0FF",
    "JavaScript": "#FACC15",
    "TypeScript": "#38BDF8",
    "C++": "#818CF8",
    "C": "#A5B4FC",
    "Java": "#FB923C",
    "HTML": "#F472B6",
    "CSS": "#A855F7",
    "Shell": "#34D399",
    "Jupyter Notebook": "#F59E0B",
}
FALLBACK_COLORS = ["#00F0FF", "#38BDF8", "#818CF8", "#A855F7", "#34D399", "#FACC15"]


def _headers() -> Dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-telemetry-gen"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def fetch_github_stats(username: str) -> dict:
    """Fetch user profile, repositories, and aggregated language bytes from GitHub REST API."""
    hdrs = _headers()
    user_resp = requests.get(f"https://api.github.com/users/{username}", headers=hdrs, timeout=15)
    user_resp.raise_for_status()
    user = user_resp.json()

    repos_resp = requests.get(
        f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
        headers=hdrs,
        timeout=15,
    )
    repos_resp.raise_for_status()
    repos = repos_resp.json()

    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)
    own_repos = [r for r in repos if not r.get("fork", False)]

    lang_bytes: Dict[str, int] = defaultdict(int)
    for repo in own_repos:
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            lr = requests.get(lang_url, headers=hdrs, timeout=10)
            if lr.status_code == 200:
                for lang, b in lr.json().items():
                    lang_bytes[lang] += int(b)
        except requests.RequestException:
            continue

    # Fallback to primary repo language counts if byte API was unavailable
    if not lang_bytes:
        for repo in own_repos:
            lang = repo.get("language")
            if lang:
                lang_bytes[lang] += max(repo.get("size", 1), 1)

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs: List[Tuple[str, float, str]] = []
    for idx, (lang, b) in enumerate(sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]):
        pct = (b / total_bytes) * 100.0
        color = LANG_COLORS.get(lang, FALLBACK_COLORS[idx % len(FALLBACK_COLORS)])
        sorted_langs.append((lang, pct, color))

    created_year = (user.get("created_at") or "2025")[:4]
    return {
        "login": user.get("login", username),
        "public_repos": user.get("public_repos", len(own_repos)),
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "stars": total_stars,
        "forks": total_forks,
        "created_year": created_year,
        "languages": sorted_langs,
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def render_svg(stats: dict) -> str:
    """Render a crisp 880x260 obsidian cyber-HUD telemetry SVG sized 1:1 for GitHub README."""
    langs: List[Tuple[str, float, str]] = stats["languages"]
    bar_width = 256.0
    bar_segments: List[str] = []
    cursor_x = 0.0
    for lang, pct, color in langs:
        seg_w = max(bar_width * (pct / 100.0), 3.0)
        if cursor_x + seg_w > bar_width:
            seg_w = max(bar_width - cursor_x, 0.0)
        if seg_w > 0:
            bar_segments.append(
                f'<rect x="{cursor_x:.2f}" y="0" width="{seg_w:.2f}" height="10" fill="{color}"/>'
            )
            cursor_x += seg_w

    lang_rows: List[str] = []
    for idx, (lang, pct, color) in enumerate(langs):
        col = idx % 2
        row = idx // 2
        lx = col * 132
        ly = row * 40
        safe_lang = html.escape(lang if len(lang) <= 10 else lang[:9] + "…")
        lang_rows.append(
            f"""
            <g transform="translate({lx}, {ly})">
              <circle cx="5" cy="9" r="4" fill="{color}"/>
              <text x="15" y="13" fill="#E2E8F0" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="700">{safe_lang}</text>
              <text x="122" y="13" text-anchor="end" fill="#94A3B8" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="11.5">{pct:.0f}%</text>
              <rect x="15" y="21" width="107" height="4" rx="2" fill="#1E293B"/>
              <rect x="15" y="21" width="{max(min(pct * 1.07, 107.0), 4.0):.1f}" height="4" rx="2" fill="{color}" fill-opacity="0.9"/>
            </g>
            """
        )

    focus_domains = [
        ("AI & MACHINE LEARNING", 94, "#00F0FF"),
        ("QUANTUM COMPUTING", 88, "#38BDF8"),
        ("3D GRAPHICS & VISION", 90, "#818CF8"),
        ("QUANT & CYBERSECURITY", 84, "#22C55E"),
    ]
    focus_rows: List[str] = []
    for idx, (label, score, color) in enumerate(focus_domains):
        fy = idx * 42
        fill_w = (score / 100.0) * 236.0
        focus_rows.append(
            f"""
            <g transform="translate(0, {fy})">
              <text x="0" y="13" fill="#E2E8F0" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="700">{html.escape(label)}</text>
              <text x="236" y="13" text-anchor="end" fill="{color}" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="800">{score}%</text>
              <rect x="0" y="21" width="236" height="7" rx="3.5" fill="#0F172A" stroke="#1E293B" stroke-width="0.8"/>
              <rect x="0" y="21" width="{fill_w:.1f}" height="7" rx="3.5" fill="{color}"/>
            </g>
            """
        )

    return f"""<svg width="880" height="260" viewBox="0 0 880 260" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="panelBg" x1="0" y1="0" x2="880" y2="260" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#050814"/>
      <stop offset="50%" stop-color="#091124"/>
      <stop offset="100%" stop-color="#050814"/>
    </linearGradient>
    <clipPath id="langBarClip">
      <rect x="0" y="0" width="256" height="10" rx="5"/>
    </clipPath>
  </defs>

  <rect x="1" y="1" width="878" height="258" rx="14" fill="url(#panelBg)" stroke="#1E293B" stroke-width="1.5"/>

  <!-- Column Dividers -->
  <line x1="296" y1="22" x2="296" y2="238" stroke="#1E293B" stroke-width="1.2"/>
  <line x1="600" y1="22" x2="600" y2="238" stroke="#1E293B" stroke-width="1.2"/>

  <!-- Panel 1: GitHub Telemetry -->
  <g transform="translate(24, 28)">
    <circle cx="5" cy="7" r="4.5" fill="#00F0FF"/>
    <text x="18" y="12" fill="#00F0FF" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="13" font-weight="800" letter-spacing="1.2">GITHUB STATS</text>

    <g transform="translate(0, 30)">
      <rect x="0" y="0" width="120" height="66" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1.2"/>
      <text x="12" y="23" fill="#94A3B8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">REPOS</text>
      <text x="12" y="51" fill="#F8FAFC" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="25" font-weight="800">{stats["public_repos"]}</text>

      <rect x="130" y="0" width="120" height="66" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1.2"/>
      <text x="142" y="23" fill="#94A3B8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">STARS</text>
      <text x="142" y="51" fill="#00F0FF" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="25" font-weight="800">{stats["stars"]}</text>

      <rect x="0" y="76" width="120" height="66" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1.2"/>
      <text x="12" y="99" fill="#94A3B8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">FOLLOWERS</text>
      <text x="12" y="127" fill="#A5B4FC" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="25" font-weight="800">{stats["followers"]}</text>

      <rect x="130" y="76" width="120" height="66" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1.2"/>
      <text x="142" y="99" fill="#94A3B8" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700">SINCE</text>
      <text x="142" y="127" fill="#4ADE80" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="25" font-weight="800">{html.escape(stats["created_year"])}</text>
    </g>

    <text x="0" y="202" fill="#64748B" font-family="'JetBrains Mono', monospace" font-size="11">
      SYNCED {html.escape(stats["updated_utc"])} · @{html.escape(stats["login"])}
    </text>
  </g>

  <!-- Panel 2: Language Spectrum -->
  <g transform="translate(320, 28)">
    <circle cx="5" cy="7" r="4.5" fill="#38BDF8"/>
    <text x="18" y="12" fill="#38BDF8" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="13" font-weight="800" letter-spacing="1.2">TOP LANGUAGES</text>

    <g transform="translate(0, 34)" clip-path="url(#langBarClip)">
      <rect x="0" y="0" width="256" height="10" fill="#1E293B"/>
      {''.join(bar_segments)}
    </g>

    <g transform="translate(0, 66)">
      {''.join(lang_rows)}
    </g>
  </g>

  <!-- Panel 3: Systems Focus -->
  <g transform="translate(622, 28)">
    <circle cx="5" cy="7" r="4.5" fill="#22C55E"/>
    <text x="18" y="12" fill="#4ADE80" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="13" font-weight="800" letter-spacing="1.2">CORE DOMAINS</text>

    <g transform="translate(0, 34)">
      {''.join(focus_rows)}
    </g>
  </g>
</svg>
"""


def main() -> None:
    stats = fetch_github_stats(USERNAME)
    svg = render_svg(stats)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} for @{stats['login']} ({len(stats['languages'])} languages)")


if __name__ == "__main__":
    main()
