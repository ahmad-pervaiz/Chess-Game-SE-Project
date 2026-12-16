#!/usr/bin/env bash
set -euo pipefail
project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source_dir="${project_dir}/dist/ChessGame"
install_dir="${XDG_DATA_HOME:-${HOME}/.local/share}/ChessGame"
desktop_dir="${XDG_DATA_HOME:-${HOME}/.local/share}/applications"
if [[ ! -x "${source_dir}/ChessGame" ]]; then
  echo "Build dist/ChessGame first with PyInstaller." >&2
  exit 1
fi
mkdir -p "${install_dir}" "${desktop_dir}"
cp -a "${source_dir}/." "${install_dir}/"
sed "s|@EXECUTABLE@|${install_dir}/ChessGame|" "${project_dir}/packaging/chessgame.desktop.in" > "${desktop_dir}/chessgame.desktop"
chmod +x "${desktop_dir}/chessgame.desktop"
echo "Installed ChessGame to ${install_dir}"
