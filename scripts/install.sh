#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="human-craft-ppt"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

MODE="symlink"
TARGET_MODE="detected"
CUSTOM_AGENTS=""
PROJECT_DIR=""
ACTION="install"

usage() {
  cat <<'EOF'
Usage: bash scripts/install.sh [OPTIONS]

Install or sync human-craft-ppt across AI coding/work agents.

Options:
  --detected               Auto-detect installed agents on this machine (default)
  --all                    Install to all supported global agent directories
  --agent <list>           Comma-separated targets:
                           agents,codex,workbuddy,codebuddy,zcode,qoder,qoder-cn,
                           dsh,cursor,claude,antigravity,opencode,trae,trae-cn
  --project <dir>          Install into a specific project workspace (.agents/.cursor/etc.)
  --copy                   Copy files instead of creating symlinks
  --symlink                Create symlinks to this repo (default)
  --status                 Show current installation status across agents
  --uninstall              Remove installed symlinks/copies for selected targets
  -h, --help               Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --detected)   TARGET_MODE="detected"; shift ;;
    --all)        TARGET_MODE="all"; shift ;;
    --agent)      TARGET_MODE="custom"; CUSTOM_AGENTS="${2:-}"; shift 2 ;;
    --project)    TARGET_MODE="project"; PROJECT_DIR="${2:-}"; shift 2 ;;
    --copy)       MODE="copy"; shift ;;
    --symlink)    MODE="symlink"; shift ;;
    --status)     ACTION="status"; shift ;;
    --uninstall)  ACTION="uninstall"; shift ;;
    -h|--help)    usage; exit 0 ;;
    *)            echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

agent_global_dir() {
  case "$1" in
    agents)      echo "${HOME}/.agents/skills" ;;
    codex)       echo "${HOME}/.codex/skills" ;;
    workbuddy)   echo "${HOME}/.workbuddy/skills" ;;
    codebuddy)   echo "${HOME}/.codebuddy/skills" ;;
    zcode)       echo "${HOME}/.zcode/skills" ;;
    qoder)       echo "${HOME}/.qoder/skills" ;;
    qoder-cn)    echo "${HOME}/.qoder-cn/skills" ;;
    dsh)         echo "${HOME}/.dsh/skills" ;;
    cursor)      echo "${HOME}/.cursor/skills" ;;
    claude)      echo "${HOME}/.claude/skills" ;;
    antigravity) echo "${HOME}/.gemini/config/skills" ;;
    opencode)    echo "${HOME}/.opencode/skills" ;;
    trae)        echo "${HOME}/.trae/skills" ;;
    trae-cn)     echo "${HOME}/.trae-cn/skills" ;;
    *)           return 1 ;;
  esac
}

agent_root_dir() {
  case "$1" in
    agents)      echo "${HOME}/.agents" ;;
    codex)       echo "${HOME}/.codex" ;;
    workbuddy)   echo "${HOME}/.workbuddy" ;;
    codebuddy)   echo "${HOME}/.codebuddy" ;;
    zcode)       echo "${HOME}/.zcode" ;;
    qoder)       echo "${HOME}/.qoder" ;;
    qoder-cn)    echo "${HOME}/.qoder-cn" ;;
    dsh)         echo "${HOME}/.dsh" ;;
    cursor)      echo "${HOME}/.cursor" ;;
    claude)      echo "${HOME}/.claude" ;;
    antigravity) echo "${HOME}/.gemini" ;;
    opencode)    echo "${HOME}/.opencode" ;;
    trae)        echo "${HOME}/.trae" ;;
    trae-cn)     echo "${HOME}/.trae-cn" ;;
    *)           return 1 ;;
  esac
}

ALL_AGENTS=(agents codex workbuddy codebuddy zcode qoder qoder-cn dsh cursor claude antigravity opencode trae trae-cn)

install_one() {
  local label="$1"
  local dest_parent="$2"
  local dest="${dest_parent}/${SKILL_NAME}"

  if [[ "${ACTION}" == "status" ]]; then
    if [[ -L "${dest}" ]]; then
      printf "  [LINK] %-12s -> %s (target: %s)\n" "${label}" "${dest}" "$(readlink "${dest}")"
    elif [[ -d "${dest}" ]]; then
      printf "  [DIR ] %-12s -> %s\n" "${label}" "${dest}"
    else
      printf "  [NONE] %-12s -> %s\n" "${label}" "${dest}"
    fi
    return 0
  fi

  if [[ "${ACTION}" == "uninstall" ]]; then
    if [[ "$(cd "$(dirname "${dest}")" 2>/dev/null && pwd)/$(basename "${dest}")" == "${SKILL_ROOT}" ]]; then
      printf "  [SKIP] %-12s -> %s is the canonical source repo\n" "${label}" "${dest}"
      return 0
    fi
    if [[ -L "${dest}" || -d "${dest}" ]]; then
      rm -rf "${dest}"
      printf "  [DEL ] %-12s -> removed %s\n" "${label}" "${dest}"
    fi
    return 0
  fi

  mkdir -p "${dest_parent}"
  local abs_dest_parent
  abs_dest_parent="$(cd "${dest_parent}" && pwd)"
  local abs_dest="${abs_dest_parent}/${SKILL_NAME}"

  if [[ "${abs_dest}" == "${SKILL_ROOT}" ]]; then
    printf "  [SRC ] %-12s -> %s (already canonical repo)\n" "${label}" "${abs_dest}"
    return 0
  fi

  if [[ "${MODE}" == "symlink" ]]; then
    rm -rf "${abs_dest}"
    ln -sfn "${SKILL_ROOT}" "${abs_dest}"
    printf "  [OK  ] %-12s -> symlink %s -> %s\n" "${label}" "${abs_dest}" "${SKILL_ROOT}"
  else
    rm -rf "${abs_dest}"
    mkdir -p "${abs_dest}"
    cp -R "${SKILL_ROOT}/SKILL.md" "${SKILL_ROOT}/references" "${SKILL_ROOT}/scripts" "${SKILL_ROOT}/adapters" "${abs_dest}/"
    printf "  [OK  ] %-12s -> copied to %s\n" "${label}" "${abs_dest}"
  fi
}

if [[ "${TARGET_MODE}" == "project" ]]; then
  if [[ -z "${PROJECT_DIR}" ]]; then
    echo "Error: --project requires a directory path" >&2
    exit 1
  fi
  mkdir -p "${PROJECT_DIR}"
  PROJECT_ABS="$(cd "${PROJECT_DIR}" && pwd)"
  echo "Installing ${SKILL_NAME} into project workspace: ${PROJECT_ABS}"
  install_one "agents-proj" "${PROJECT_ABS}/.agents/skills"
  install_one "cursor-proj" "${PROJECT_ABS}/.cursor/skills"
  if [[ "${ACTION}" == "install" && -f "${SKILL_ROOT}/adapters/cursor/human-craft-ppt.mdc" ]]; then
    mkdir -p "${PROJECT_ABS}/.cursor/rules"
    cp "${SKILL_ROOT}/adapters/cursor/human-craft-ppt.mdc" "${PROJECT_ABS}/.cursor/rules/human-craft-ppt.mdc"
    printf "  [OK  ] %-12s -> installed %s/.cursor/rules/human-craft-ppt.mdc\n" "cursor-rule" "${PROJECT_ABS}"
  fi
  exit 0
fi

TARGETS=()
if [[ "${TARGET_MODE}" == "all" ]]; then
  TARGETS=("${ALL_AGENTS[@]}")
elif [[ "${TARGET_MODE}" == "custom" ]]; then
  IFS=',' read -ra RAW <<< "${CUSTOM_AGENTS}"
  for item in "${RAW[@]}"; do
    trimmed="$(echo "${item}" | tr -d '[:space:]')"
    [[ -n "${trimmed}" ]] && TARGETS+=("${trimmed}")
  done
else
  for a in "${ALL_AGENTS[@]}"; do
    root_dir="$(agent_root_dir "${a}")"
    if [[ -d "${root_dir}" || "${a}" == "agents" ]]; then
      TARGETS+=("${a}")
    fi
  done
fi

echo "[${ACTION}] ${SKILL_NAME} (source: ${SKILL_ROOT}, mode: ${MODE})"
for a in "${TARGETS[@]}"; do
  dest_parent="$(agent_global_dir "${a}")" || { echo "  [WARN] Unknown agent: ${a}" >&2; continue; }
  install_one "${a}" "${dest_parent}"
done

echo "Done."
