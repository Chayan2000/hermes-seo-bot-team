#!/usr/bin/env bash
# Restore the 6-bot SEO team onto a new Hermes install.
# Run from the repo root on the NEW device: bash setup.sh
set -e

HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
echo "Target Hermes home: $HERMES_HOME"

BOTS=(cro-specialist digital-pr seo-researcher seo-writer tech-auditor seo-coordinator)

echo
echo "=== 1. Installing the hermes-seo plugin (42+ reference SEO skills) ==="
hermes plugins install hermes-seo --force || echo "  (already installed or failed — check manually)"

echo
echo "=== 2. Creating profiles and copying configs ==="
for p in "${BOTS[@]}"; do
  mkdir -p "$HERMES_HOME/profiles/$p"
  cp "profiles/$p/config.yaml" "$HERMES_HOME/profiles/$p/config.yaml"
  echo "  $p: config.yaml copied"
done

echo
echo "=== 3. Installing custom skills (orchestrator, quality gates, output validator) ==="
mkdir -p "$HERMES_HOME/skills/seo"
cp -r skills/seo/* "$HERMES_HOME/skills/seo/"
# Also give the coordinator its own copy (it reads from its profile skills dir)
mkdir -p "$HERMES_HOME/profiles/seo-coordinator/skills/seo"
cp -r skills/seo/* "$HERMES_HOME/profiles/seo-coordinator/skills/seo/"
echo "  done"

echo
echo "=== 4. Credentials — NOT copied (secrets never go in git) ==="
echo "  Copy .env.example to each profile's .env and fill in keys:"
for p in "${BOTS[@]}"; do
  if [ ! -f "$HERMES_HOME/profiles/$p/.env" ]; then
    cp .env.example "$HERMES_HOME/profiles/$p/.env"
    echo "  $p/.env created from template — EDIT IT with real keys"
  fi
done

echo
echo "=== 5. Manual steps required on this device ==="
cat <<'EOF'
  a) Add NVIDIA_API_KEY to every profile's .env (same key can be reused).
  b) Connect Anthropic + OpenAI/Codex ONCE at the top level:
       Hermes Desktop -> Settings -> Connected Providers -> Connect
     (fallback_providers in each bot's config.yaml already points at
      anthropic/claude-haiku-4-5 + claude-sonnet-4-6, and
      openai-codex/gpt-5.6-luna + gpt-5.6-terra — just needs auth.)
  c) Verify each bot's fallback chain works:
       for p in cro-specialist digital-pr seo-researcher seo-writer tech-auditor seo-coordinator; do
         hermes -p "$p" fallback check --live
       done
  d) Groups are Desktop-UI-only (no CLI import). Recreate manually:
       Desktop App -> Group chats -> + -> select 6 bots -> name it -> Create
     (Desktop caps a group at 6 members; do NOT add the main/default Hermes bot.)
  e) If using the Google Search Console / GA4 MCP server, point
     GOOGLE_OAUTH_CLIENT_FILE at a real client_secret.json on this device.
EOF

echo
echo "Setup script finished. Follow the manual steps above to go live."
