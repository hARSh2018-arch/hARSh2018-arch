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
    """Render a cohesive 1200x310 obsidian cyber-HUD telemetry SVG."""
    langs: List[Tuple[str, float, str]] = stats["languages"]
    bar_width = 336.0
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
        lx = col * 176
        ly = row * 40
        safe_lang = html.escape(lang if len(lang) <= 13 else lang[:12] + "…")
        lang_rows.append(
            f"""
            <g transform="translate({lx}, {ly})">
              <circle cx="6" cy="8" r="4" fill="{color}"/>
              <text x="18" y="12" fill="#E2E8F0" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="600">{safe_lang}</text>
              <text x="158" y="12" text-anchor="end" fill="#94A3B8" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="11.5">{pct:.1f}%</text>
              <rect x="18" y="20" width="140" height="3" rx="1.5" fill="#1E293B"/>
              <rect x="18" y="20" width="{max(min(pct * 1.4, 140.0), 4.0):.1f}" height="3" rx="1.5" fill="{color}" fill-opacity="0.85"/>
            </g>
            """
        )

    focus_domains = [
        ("AI & MACHINE LEARNING", 94, "#00F0FF"),
        ("QUANTUM COMPUTING", 88, "#38BDF8"),
        ("3D GRAPHICS & VISION", 90, "#818CF8"),
        ("QUANT & CYBERSECURITY", 84, "#A855F7"),
    ]
    focus_rows: List[str] = []
    for idx, (label, score, color) in enumerate(focus_domains):
        fy = idx * 44
        fill_w = (score / 100.0) * 290.0
        focus_rows.append(
            f"""
            <g transform="translate(0, {fy})">
              <text x="0" y="12" fill="#CBD5E1" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="11.5" font-weight="600">{html.escape(label)}</text>
              <text x="290" y="12" text-anchor="end" fill="{color}" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="11.5" font-weight="700">{score}%</text>
              <rect x="0" y="20" width="290" height="6" rx="3" fill="#0F172A" stroke="#1E293B" stroke-width="0.8"/>
              <rect x="0" y="20" width="{fill_w:.1f}" height="6" rx="3" fill="{color}"/>
            </g>
            """
        )

    return f"""<svg width="1200" height="300" viewBox="0 0 1200 300" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="panelBg" x1="0" y1="0" x2="1200" y2="300" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#050814"/>
      <stop offset="50%" stop-color="#091124"/>
      <stop offset="100%" stop-color="#050814"/>
    </linearGradient>
    <clipPath id="langBarClip">
      <rect x="0" y="0" width="336" height="10" rx="5"/>
    </clipPath>
  </defs>

  <rect x="1" y="1" width="1198" height="298" rx="14" fill="url(#panelBg)" stroke="#1E293B" stroke-width="1.5"/>

  <!-- Column Dividers -->
  <line x1="395" y1="26" x2="395" y2="274" stroke="#1E293B" stroke-width="1"/>
  <line x1="815" y1="26" x2="815" y2="274" stroke="#1E293B" stroke-width="1"/>

  <!-- Panel 1: GitHub Telemetry -->
  <g transform="translate(32, 34)">
    <circle cx="5" cy="7" r="4" fill="#00F0FF"/>
    <text x="18" y="11" fill="#00F0FF" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="700" letter-spacing="1.6">GITHUB TELEMETRY</text>

    <g transform="translate(0, 34)">
      <!-- Stat Cards 2x2 -->
      <rect x="0" y="0" width="158" height="72" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1"/>
      <text x="16" y="25" fill="#64748B" font-family="'JetBrains Mono', monospace" font-size="10.5" letter-spacing="1">REPOSITORIES</text>
      <text x="16" y="54" fill="#F8FAFC" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="26" font-weight="800">{stats["public_repos"]}</text>

      <rect x="172" y="0" width="158" height="72" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1"/>
      <text x="188" y="25" fill="#64748B" font-family="'JetBrains Mono', monospace" font-size="10.5" letter-spacing="1">STARS EARNED</text>
      <text x="188" y="54" fill="#00F0FF" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="26" font-weight="800">{stats["stars"]}</text>

      <rect x="0" y="86" width="158" height="72" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1"/>
      <text x="16" y="111" fill="#64748B" font-family="'JetBrains Mono', monospace" font-size="10.5" letter-spacing="1">FOLLOWERS</text>
      <text x="16" y="140" fill="#A5B4FC" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="26" font-weight="800">{stats["followers"]}</text>

      <rect x="172" y="86" width="158" height="72" rx="10" fill="#0B1324" stroke="#1E293B" stroke-width="1"/>
      <text x="188" y="111" fill="#64748B" font-family="'JetBrains Mono', monospace" font-size="10.5" letter-spacing="1">ACTIVE SINCE</text>
      <text x="188" y="140" fill="#38BDF8" font-family="'SF Pro Display', 'Segoe UI', sans-serif" font-size="26" font-weight="800">{html.escape(stats["created_year"])}</text>
    </g>

    <text x="0" y="226" fill="#475569" font-family="'JetBrains Mono', monospace" font-size="10.5">
      SYNCED {html.escape(stats["updated_utc"])} · @{html.escape(stats["login"])}
    </text>
  </g>

  <!-- Panel 2: Language Spectrum -->
  <g transform="translate(430, 34)">
    <circle cx="5" cy="7" r="4" fill="#38BDF8"/>
    <text x="18" y="11" fill="#38BDF8" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="700" letter-spacing="1.6">LANGUAGE SPECTRUM</text>

    <g transform="translate(0, 38)" clip-path="url(#langBarClip)">
      <rect x="0" y="0" width="336" height="10" fill="#1E293B"/>
      {''.join(bar_segments)}
    </g>

    <g transform="translate(0, 74)">
      {''.join(lang_rows)}
    </g>
  </g>

  <!-- Panel 3: Systems Focus -->
  <g transform="translate(852, 34)">
    <circle cx="5" cy="7" r="4" fill="#818CF8"/>
    <text x="18" y="11" fill="#818CF8" font-family="'JetBrains Mono', 'Fira Code', monospace" font-size="12" font-weight="700" letter-spacing="1.6">DOMAIN ARCHITECTURE</text>

    <g transform="translate(0, 42)">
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
