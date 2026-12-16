#!/usr/bin/env bash
set -euo pipefail
install_dir="${XDG_DATA_HOME:-${HOME}/.local/share}/ChessGame"
desktop_file="${XDG_DATA_HOME:-${HOME}/.local/share}/applications/chessgame.desktop"
if [[ -f "${desktop_file}" ]]; then
  unlink "${desktop_file}"
fi
if [[ -d "${install_dir}" && -x "${install_dir}/ChessGame" ]]; then
  rm -r -- "${install_dir}"
fi
echo "User game data was preserved."
