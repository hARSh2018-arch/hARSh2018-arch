#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OWNER="hARSh2018-arch"

echo "=== GitHub Profile & Repository Overhaul ==="

# 1. Ensure git identity is configured
if ! git config --global user.name >/dev/null 2>&1; then
  git config --global user.name "Harsh Singh Tomar"
  echo "[git] Set user.name = Harsh Singh Tomar"
fi
if ! git config --global user.email >/dev/null 2>&1; then
  git config --global user.email "ht3322@srmist.edu.in"
  echo "[git] Set user.email = ht3322@srmist.edu.in"
fi

# 2. Check gh CLI authentication
if ! gh auth status >/dev/null 2>&1; then
  echo ""
  echo "[!] GitHub CLI (gh) is not logged in yet."
  echo "    Run: gh auth login -s user,repo,workflow"
  echo "    Then re-run: bash $REPO_DIR/apply_github_profile.sh"
  exit 1
fi

# 3. Update GitHub profile fields
echo "[1/4] Updating GitHub profile metadata..."
gh api -X PATCH /user \
  -f name="Harsh Singh Tomar" \
  -f bio="B.Tech CSE '29 @ SRM IST (9.67 CGPA) · AI & Machine Learning · Quantum Computing · 3D Spatial Graphics · Quant & Cybersecurity" \
  -f company="SRM Institute of Science and Technology" \
  -f location="Chennai, India" \
  -f blog="https://harsh2018-arch.github.io/DEV-FOLIO/" \
  -F hireable=true >/dev/null
echo "  -> Updated name, bio, company, location, hireable."

# 4. Update public repository descriptions & topics
echo "[2/4] Updating repository descriptions & topics..."

gh repo edit "$OWNER/hARSh2018-arch" \
  --description "Cyber-HUD GitHub Profile · Automated Telemetry, LeetCode/HackerRank Heatmaps & Contribution Snake" \
  --add-topic "github-profile,readme,svg,automation,github-actions" || true

gh repo edit "$OWNER/Quantum-Signal-Intelligence-Lab" \
  --description "Interactive RF & Quantum signal intelligence platform with Qiskit simulation, async FastAPI backend, and 3D Three.js IQ constellation visualizer." \
  --add-topic "quantum-computing,qiskit,fastapi,threejs,signal-processing,python,nextjs" || true

gh repo edit "$OWNER/QUANTUM-SPHERE-VISUALISER" \
  --description "Interactive 3D Bloch Sphere / Q-Sphere qubit state visualizer mapping quantum amplitudes in real time." \
  --add-topic "quantum-computing,bloch-sphere,3d-visualization,webgl,threejs" || true

gh repo edit "$OWNER/Adversarial-Quant-Execution-Engine-AQEE-" \
  --description "Asynchronous, threat-reactive Python L2 order-book execution engine computing Market Toxicity Scores with decoy honey-orders & microsecond jitter." \
  --add-topic "quantitative-finance,algorithmic-trading,asyncio,python,order-book,hft" || true

gh repo edit "$OWNER/SentinelCore-Threat-Reactive-Authentication-Engine" \
  --description "Self-defending cryptographic authentication engine analyzing inbound threat telemetry to dynamically harden verification & deploy countermeasures." \
  --add-topic "cybersecurity,cryptography,authentication,threat-detection,python" || true

gh repo edit "$OWNER/qrforge" \
  --description "Offline-first TypeScript QR studio with instant previews, strict schema validation, WCAG contrast checks, logo watermarking & PNG/SVG export." \
  --add-topic "typescript,react,qr-code,offline-first,accessibility,wcag" || true

gh repo edit "$OWNER/KISAAN" \
  --description "Bilingual applied-ML agriculture platform providing soil classification, weather insights, and crop recommendations." \
  --add-topic "machine-learning,agriculture,python,scikit-learn,applied-ml" || true

gh repo edit "$OWNER/Acaentia" \
  --description "Modular AI-powered academic dashboard for attendance tracking, GPA/SGPA calculation, and target grade prediction." \
  --add-topic "edtech,javascript,academic-dashboard,gpa-calculator" || true

# 5. Commit & push profile repo changes
echo "[3/4] Pushing profile README & SVG assets to origin/main..."
cd "$REPO_DIR"
gh auth setup-git
git add -A
if ! git diff --staged --quiet; then
  git commit -m "feat(profile): high-tech cyber-HUD profile overhaul & automated telemetry"
fi
git push origin main

# 6. Trigger workflows so snake & telemetry refresh on GitHub immediately
echo "[4/4] Triggering GitHub Actions workflows..."
gh workflow run "generate snake animation" --repo "$OWNER/hARSh2018-arch" || true
gh workflow run "Update GitHub Telemetry SVG" --repo "$OWNER/hARSh2018-arch" || true

echo ""
echo "=== Done! Visit https://github.com/$OWNER to view your upgraded profile. ==="
echo "Tip: Pin these 6 repos on your profile page (Customize your pins):"
echo "  1. Quantum-Signal-Intelligence-Lab"
echo "  2. Adversarial-Quant-Execution-Engine-AQEE-"
echo "  3. SentinelCore-Threat-Reactive-Authentication-Engine"
echo "  4. QUANTUM-SPHERE-VISUALISER"
echo "  5. qrforge"
echo "  6. KISAAN"
