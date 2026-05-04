#!/usr/bin/env bash

# push_to_github.sh – create a GitHub repository (if it doesn't exist) and push the current project.
# ------------------------------------------------------------
# Prerequisites:
#   * You have exported a GitHub Personal Access Token with the `repo` scope in the env var GITHUB_TOKEN.
#   * The token must have no spaces and be a valid "github_pat_..." token.
#   * You are running this script from the root of the project you want to push.
# ------------------------------------------------------------

set -euo pipefail

# ----------- Configuration -----------
# Repository name – change if you want a different name.
REPO_NAME="command-center-app"
# Description (optional, can be empty)
REPO_DESC="Command Center application – auto‑pushed by script"
# Visibility: public or private
REPO_VISIBILITY="public"   # or "private"
# ------------------------------------------------------------

# ---- Sanity checks ----
if [[ -z "${GITHUB_TOKEN-}" ]]; then
  echo "Error: GITHUB_TOKEN environment variable is not set."
  echo "Export it before running this script, e.g.:"
  echo "  export GITHUB_TOKEN=github_pat_XXXXXX"
  exit 1
fi

# Determine GitHub username associated with the token
USERNAME=$(curl -s -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user | grep -m1 '"login"' | cut -d '"' -f4)
if [[ -z "$USERNAME" ]]; then
  echo "Error: Unable to determine GitHub username from token."
  exit 1
fi

echo "Authenticated as GitHub user: $USERNAME"

# ---- Create repository via GitHub API (ignore error if it already exists) ----
CREATE_PAYLOAD=$(cat <<EOF
{
  "name": "$REPO_NAME",
  "description": "$REPO_DESC",
  "private": $( [[ "$REPO_VISIBILITY" == "private" ]] && echo true || echo false )
}
EOF
)

# Try to create the repo; if it already exists, the API returns 422 – we can ignore that.
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
  -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Content-Type: application/json" \
  -d "$CREATE_PAYLOAD" \
  https://api.github.com/user/repos)

if [[ "$HTTP_STATUS" -eq 201 ]]; then
  echo "Repository \"$REPO_NAME\" created successfully on GitHub."
elif [[ "$HTTP_STATUS" -eq 422 ]]; then
  echo "Repository \"$REPO_NAME\" already exists – continuing."
elif [[ "$HTTP_STATUS" -ne 200 && "$HTTP_STATUS" -ne 201 ]]; then
  echo "Failed to create repository (HTTP $HTTP_STATUS)."
  exit 1
fi

# ---- Set remote URL (using token for authentication) ----
REMOTE_URL="https://$GITHUB_TOKEN@github.com/$USERNAME/$REPO_NAME.git"
# Remove any existing origin to avoid conflicts
if git remote get-url origin >/dev/null 2>&1; then
  git remote remove origin
fi
git remote add origin "$REMOTE_URL"

echo "Remote 'origin' set to $REMOTE_URL"

# ---- Add, commit, and push ----
# Ensure all files are staged (including new README/.gitignore) – ignore .git files.
git add .
# If there is nothing to commit (e.g., already committed), skip.
if git diff-index --quiet HEAD --; then
  echo "No changes to commit."
else
  git commit -m "Initial commit – auto‑pushed by push_to_github.sh"
fi

git push -u origin main

echo "Push complete. Visit https://github.com/$USERNAME/$REPO_NAME to see your repo."

# ------------------------------------------------------------
# End of script
