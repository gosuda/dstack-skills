#!/usr/bin/env bash
set -euo pipefail

repository=gosuda/dstack-skills
marketplace=dstack
supported_agents=(claude codex omp grok agy hermes)

die() {
  printf 'dstack-skills install: %s\n' "$*" >&2
  exit 1
}

run() {
  printf '+ %s\n' "$*"
  "$@" </dev/null
}

has_command() {
  command -v "$1" >/dev/null 2>&1
}

is_supported_agent() {
  local candidate
  for candidate in "${supported_agents[@]}"; do
    if [ "$candidate" = "$1" ]; then
      return 0
    fi
  done
  return 1
}

select_agents() {
  local requested="${DSTACK_AGENTS:-}" agent
  if [ -z "$requested" ]; then
    for agent in "${supported_agents[@]}"; do
      if has_command "$agent"; then
        printf '%s ' "$agent"
      fi
    done
    printf '\n'
    return
  fi
  for agent in ${requested//,/ }; do
    is_supported_agent "$agent" || die "unsupported agent '$agent'; choose from ${supported_agents[*]}"
    has_command "$agent" || die "agent '$agent' is not on PATH"
  done
  printf '%s\n' "${requested//,/ }"
}

select_plugins() {
  local requested="${DSTACK_PLUGINS:-dstack-core dstack-code}" plugin
  for plugin in ${requested//,/ }; do
    [[ "$plugin" =~ ^[a-z0-9-]+$ ]] || die "invalid plugin name '$plugin'"
  done
  printf '%s\n' "${requested//,/ }"
}

add_marketplace() {
  printf '+ %s plugin marketplace add %s\n' "$1" "$repository"
  "$1" plugin marketplace add "$repository" </dev/null >/dev/null 2>&1 || true
}

install_grok_plugin() {
  local plugin="$1" listing
  listing="$(grok plugin list </dev/null 2>/dev/null || true)"
  if [[ "$listing" == *": $plugin [git: https://github.com/$repository]"* ]]; then
    run grok plugin update "$plugin"
  else
    run grok plugin install "$repository#plugins/$plugin" --trust
  fi
}

install_plugin() {
  local agent="$1" plugin="$2"
  case "$agent" in
    claude) run claude plugin install "$plugin@$marketplace" ;;
    codex) run codex plugin add "$plugin@$marketplace" ;;
    omp) run omp plugin install --force "$plugin@$marketplace" ;;
    grok) install_grok_plugin "$plugin" ;;
    agy) run agy plugin install "https://github.com/$repository/tree/main/plugins/$plugin" ;;
    hermes) run hermes plugins install "$repository/plugins/$plugin" --enable --force ;;
  esac
}

main() {
  local selection agents plugins agent plugin failures=0

  selection="$(select_plugins)"
  read -r -a plugins <<<"$selection"
  [ "${#plugins[@]}" -gt 0 ] || die "no plugins selected"
  selection="$(select_agents)"
  read -r -a agents <<<"$selection"
  [ "${#agents[@]}" -gt 0 ] \
    || die "no supported agent found on PATH; install one of: ${supported_agents[*]}"

  for agent in "${agents[@]}"; do
    printf '\n== %s\n' "$agent"
    case "$agent" in
      claude | codex | omp) add_marketplace "$agent" ;;
    esac
    for plugin in "${plugins[@]}"; do
      if ! install_plugin "$agent" "$plugin"; then
        failures=$((failures + 1))
        printf 'failed: %s plugin %s\n' "$agent" "$plugin" >&2
      fi
    done
  done

  printf '\n'
  [ "$failures" -eq 0 ] || die "$failures plugin install(s) failed"
  printf 'Installed %s for: %s\n' "${plugins[*]}" "${agents[*]}"
  printf 'Cursor and Kimi Code need manual steps: see https://github.com/%s#installation\n' "$repository"
}

main "$@"
