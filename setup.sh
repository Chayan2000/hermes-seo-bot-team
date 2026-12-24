#!/usr/bin/env bash
# Restore the 6-bot SEO team, plus the solo seo-pilot profile, onto a Hermes install
# (Windows Git Bash, macOS or Linux).
# Run from the repo root:  bash setup.sh
#
# Optional environment variables:
#   HERMES_HOME               Hermes data folder (auto-detected if unset)
#   PYTHON                    Python that runs the Google Search Console / GA4 MCP server
#                             (default: python3, then python)
#   GOOGLE_OAUTH_CLIENT_FILE  Path to your Google OAuth client_secret.json; written into
#                             each specialist's and seo-pilot's .env if that .env has no value yet
#   OBSIDIAN_VAULT_PATH       Folder where the bots keep every project (an Obsidian vault or any
#                             folder; default: the value already in a Hermes .env, else they ask)
set -euo pipefail

cd "$(dirname "$0")"

SPECIALISTS=(seo-researcher seo-writer cro-specialist digital-pr tech-auditor)
BOTS=("${SPECIALISTS[@]}" seo-coordinator)
SPECIALIST_SKILLS=(seo-output-validator seo-quality-gates)
COORDINATOR_SKILLS=(seo-output-validator seo-quality-gates seo-workflow-orchestrator)
# Solo pilot (1:1 chat, not in the group): one agent doing all six roles in stage folders.
PILOT=seo-pilot
PILOT_SKILLS=(seo-output-validator seo-quality-gates seo-workflow-orchestrator seo-pilot-workflow
              seo-research-stage seo-writing-stage seo-technical-stage seo-cro-stage seo-pr-stage)
GSC_MCP_REPO="https://github.com/Chayan2000/google-search-analytics-mcp.git"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"

# Convert a Windows path to a POSIX one when running under Git Bash; no-op elsewhere.
to_posix() { if command -v cygpath >/dev/null 2>&1; then cygpath -u "$1"; else printf '%s\n' "$1"; fi; }
# Convert to the C:/forward/slash form Hermes and Python accept on Windows; no-op elsewhere.
to_mixed() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s\n' "$1"; fi; }

# --- Locate the Hermes home -------------------------------------------------
# Hermes uses %LOCALAPPDATA%\hermes on Windows and ~/.hermes elsewhere. Ask Hermes
# itself first so a custom location is respected.
if [ -z "${HERMES_HOME:-}" ]; then
  if command -v hermes >/dev/null 2>&1 && cfg="$(hermes config path 2>/dev/null | tail -n1)" && [ -n "$cfg" ]; then
    HERMES_HOME="$(dirname "$(to_posix "$cfg")")"
  elif [ -n "${LOCALAPPDATA:-}" ]; then
    HERMES_HOME="$(to_posix "$LOCALAPPDATA")/hermes"
  else
    HERMES_HOME="$HOME/.hermes"
  fi
fi
HERMES_HOME="$(to_posix "$HERMES_HOME")"
HERMES_HOME_MIXED="$(to_mixed "$HERMES_HOME")"
echo "Target Hermes home: $HERMES_HOME"
[ -d "$HERMES_HOME" ] || { echo "ERROR: $HERMES_HOME does not exist. Start Hermes once, or set HERMES_HOME." >&2; exit 1; }

# --- Locate Python for the MCP server ----------------------------------------
if [ -z "${PYTHON:-}" ]; then
  if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys' >/dev/null 2>&1; then PYTHON=python3
  elif command -v python >/dev/null 2>&1 && python -c 'import sys' >/dev/null 2>&1; then PYTHON=python
  else PYTHON=""; fi
fi
if [ -n "$PYTHON" ]; then
  # Hermes spawns the server outside this shell, so store the interpreter's absolute path.
  PYTHON_ABS="$(to_mixed "$("$PYTHON" -c 'import sys; print(sys.executable)')")"
  echo "MCP server Python:  $PYTHON_ABS"
else
  PYTHON_ABS="python"
  echo "WARNING: no working Python found; configs will use plain 'python'. Set PYTHON and rerun."
fi

# --- Locate the projects home ------------------------------------------------
VAULT="${OBSIDIAN_VAULT_PATH:-}"
for env_file in "$HERMES_HOME/profiles/$PILOT/.env" "$HERMES_HOME/profiles/seo-coordinator/.env" "$HERMES_HOME/.env"; do
  if [ -z "$VAULT" ] && [ -f "$env_file" ]; then
    VAULT="$(sed -n 's/^OBSIDIAN_VAULT_PATH=//p' "$env_file" | tail -n1 | tr -d "\r\"'")"
  fi
done
[ -n "$VAULT" ] && VAULT="$(to_mixed "$VAULT")"
PROJECTS_HOME="${VAULT:-not set}"
echo "Projects home:      $PROJECTS_HOME"
# Escape the characters sed treats specially in a replacement.
PROJECTS_HOME_SED="$(printf '%s' "$PROJECTS_HOME" | sed 's/[\\&|]/\\&/g')"

echo
echo "=== 1. hermes-seo plugin (reference SEO skills) ==="
hermes plugins install hermes-seo --force || echo "  (install failed or already present: check 'hermes plugins list')"

echo
echo "=== 2. Google Search Console / GA4 MCP server ==="
if [ -n "$PYTHON" ] && "$PYTHON" -c 'import google_search_analytics_mcp' >/dev/null 2>&1; then
  echo "  google_search_analytics_mcp already installed"
elif [ -n "$PYTHON" ]; then
  src="$HOME/google-search-analytics-mcp"
  if [ ! -d "$src" ]; then
    git clone "$GSC_MCP_REPO" "$src" || echo "  clone failed: clone $GSC_MCP_REPO to $src yourself"
  fi
  if [ -d "$src" ]; then
    "$PYTHON" -m pip install -e "$src" && echo "  installed from $src"
  fi
else
  echo "  skipped (no Python)"
fi

echo
echo "=== 3. Profiles: config.yaml ==="
for p in "${BOTS[@]}"; do
  dest="$HERMES_HOME/profiles/$p"
  mkdir -p "$dest"
  if [ -f "$dest/config.yaml" ]; then
    cp "$dest/config.yaml" "$dest/config.yaml.bak-$STAMP"
  fi
  # The repo stores 'command: python'; pin this device's interpreter.
  sed -e "s|^    command: python\$|    command: $PYTHON_ABS|" \
      -e "s|__PROJECTS_HOME__|$PROJECTS_HOME_SED|g" \
      "profiles/$p/config.yaml" > "$dest/config.yaml"
  echo "  $p: config.yaml installed (previous copy kept as config.yaml.bak-$STAMP if one existed)"
done
# The pilot's prompt names the gate script by absolute path: fill in Python and the Hermes home.
dest="$HERMES_HOME/profiles/$PILOT"
mkdir -p "$dest"
[ -f "$dest/config.yaml" ] && cp "$dest/config.yaml" "$dest/config.yaml.bak-$STAMP"
sed -e "s|^    command: python\$|    command: $PYTHON_ABS|" \
    -e "s|__PYTHON__|$PYTHON_ABS|g" \
    -e "s|__HERMES_HOME__|$HERMES_HOME_MIXED|g" \
    -e "s|__PROJECTS_HOME__|$PROJECTS_HOME_SED|g" \
    "profiles/$PILOT/config.yaml" > "$dest/config.yaml"
echo "  $PILOT: config.yaml installed"

echo
echo "=== 4. Custom skills ==="
install_skills() {  # $1 = destination skills/seo folder, rest = skill names
  local dest="$1"; shift
  mkdir -p "$dest"
  for s in "$@"; do
    rm -rf "${dest:?}/$s"
    cp -r "skills/seo/$s" "$dest/$s"
  done
}
# Each profile reads only its own skills folder, so every bot needs its own copy.
install_skills "$HERMES_HOME/profiles/seo-coordinator/skills/seo" "${COORDINATOR_SKILLS[@]}"
echo "  seo-coordinator: ${COORDINATOR_SKILLS[*]}"
for p in "${SPECIALISTS[@]}"; do
  install_skills "$HERMES_HOME/profiles/$p/skills/seo" "${SPECIALIST_SKILLS[@]}"
  echo "  $p: ${SPECIALIST_SKILLS[*]}"
done
# The default (non-profile) Hermes bot reads $HERMES_HOME/skills.
install_skills "$HERMES_HOME/skills/seo" "${COORDINATOR_SKILLS[@]}"
echo "  default Hermes bot: ${COORDINATOR_SKILLS[*]}"
install_skills "$HERMES_HOME/profiles/$PILOT/skills/seo" "${PILOT_SKILLS[@]}"
echo "  $PILOT: ${PILOT_SKILLS[*]}"
# Skills the specialists learned while working live only on this device, not in the repo.
# Give the pilot a copy so the comparison is fair; an existing copy is left alone.
copy_learned() {  # $1 = source profile, $2 = path under its skills/
  local src="$HERMES_HOME/profiles/$1/skills/$2" dst="$HERMES_HOME/profiles/$PILOT/skills/$2"
  if [ -d "$src" ] && [ ! -e "$dst" ]; then
    mkdir -p "$(dirname "$dst")" && cp -r "$src" "$dst" && echo "  $PILOT: learned skill $2 (from $1)"
  fi
}
copy_learned seo-researcher research/seo-evidence-research
copy_learned seo-researcher research/seo-local-rank-audit
copy_learned seo-writer research/seo-geo-rank-tracking
copy_learned seo-writer seo-summary-report
copy_learned tech-auditor research/technical-seo-audit

echo
echo "=== 5. Credentials (.env per profile; never committed) ==="
for p in "${BOTS[@]}" "$PILOT"; do
  env_file="$HERMES_HOME/profiles/$p/.env"
  if [ ! -f "$env_file" ]; then
    cp .env.example "$env_file"
    echo "  $p/.env created from template: EDIT IT with real keys"
  fi
done
if [ -n "$VAULT" ]; then
  for p in "${BOTS[@]}" "$PILOT"; do
    env_file="$HERMES_HOME/profiles/$p/.env"
    # Keep an existing value unless a folder was passed for this run.
    [ -z "${OBSIDIAN_VAULT_PATH:-}" ] && grep -qE '^OBSIDIAN_VAULT_PATH=.+' "$env_file" && continue
    sed -i.bak '/^OBSIDIAN_VAULT_PATH=/d' "$env_file" && rm -f "$env_file.bak"
    printf '\nOBSIDIAN_VAULT_PATH=%s\n' "$VAULT" >> "$env_file"
    echo "  $p/.env: OBSIDIAN_VAULT_PATH set"
  done
fi
if [ -n "${GOOGLE_OAUTH_CLIENT_FILE:-}" ]; then
  oauth="$(to_mixed "$GOOGLE_OAUTH_CLIENT_FILE")"
  for p in "${SPECIALISTS[@]}" "$PILOT"; do
    env_file="$HERMES_HOME/profiles/$p/.env"
    if grep -qE '^GOOGLE_OAUTH_CLIENT_FILE=.+' "$env_file"; then
      continue
    elif grep -qE '^GOOGLE_OAUTH_CLIENT_FILE=' "$env_file"; then
      sed -i.bak "s|^GOOGLE_OAUTH_CLIENT_FILE=\$|GOOGLE_OAUTH_CLIENT_FILE=$oauth|" "$env_file" && rm -f "$env_file.bak"
    else
      printf '\nGOOGLE_OAUTH_CLIENT_FILE=%s\n' "$oauth" >> "$env_file"
    fi
    echo "  $p/.env: GOOGLE_OAUTH_CLIENT_FILE set"
  done
fi

echo
echo "=== 6. Manual steps required on this device ==="
cat <<EOF
  a) Connect Anthropic (the primary model for every bot) + OpenAI/Codex ONCE
     at the top level:
       Hermes Desktop -> Settings -> Connected Providers -> Connect
  b) Put NVIDIA_API_KEY (a fallback) in every profile's .env (the same key can
     be reused), and
     GOOGLE_OAUTH_CLIENT_FILE in each specialist's and seo-pilot's .env (or rerun this script with
     GOOGLE_OAUTH_CLIENT_FILE=/path/to/client_secret.json bash setup.sh).
     The .env files are in: $HERMES_HOME/profiles/<bot>/.env
  c) Restart the gateways so the bots pick up the new configs and skills:
       hermes gateway restart
  d) Verify each bot:
       for p in ${BOTS[*]}; do
         hermes -p "\$p" fallback check --live
         hermes -p "\$p" skills list | grep -E 'seo-(output-validator|quality-gates|workflow-orchestrator)'
       done
       for p in ${SPECIALISTS[*]} $PILOT; do hermes -p "\$p" mcp test google_search_analytics; done
       hermes -p $PILOT skills list | grep -E 'seo-(pilot-workflow|[a-z]+-stage|quality-gates)'
       "$PYTHON_ABS" "$HERMES_HOME_MIXED/profiles/$PILOT/skills/seo/seo-quality-gates/scripts/check_report.py" --help
  e) Groups are Desktop-UI-only (no CLI import). Recreate manually:
       Desktop App -> Group chats -> + -> select the 6 bots -> name it -> Create
     (Desktop caps a group at 6 members; do NOT add the main/default Hermes bot.)
  f) seo-pilot is NOT a group member: chat with it 1:1 (Desktop, or
     hermes -p $PILOT chat). See evals/README.md for the team-vs-pilot test.
EOF

echo
echo "Setup script finished. Follow the manual steps above to go live."
