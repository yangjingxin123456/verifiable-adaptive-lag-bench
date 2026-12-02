#!/usr/bin/env bash
set -euo pipefail
# Step 1: Create an empty public repository named 'verifiable-adaptive-lag-bench' on your personal GitHub (https://github.com/new)
# Step 2: Run: bash push_to_github.sh <your-github-username>
GH_USER="${1:-yangjingxin123456}"
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/${GH_USER}/verifiable-adaptive-lag-bench.git"
git push -u origin main
git push origin v1.0.0
echo "Done! Next: go to https://zenodo.org/account/settings/github/ -> flip ON 'verifiable-adaptive-lag-bench' -> create Release v1.0.0 on GitHub to mint your permanent Zenodo DOI!"
