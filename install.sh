#!/bin/bash
# 安装 / 更新 wps-live，全部放在自己的主目录里，不需要管理员权限。卸载：./install.sh --uninstall
set -e
cd "$(dirname "$(realpath "$0")")"
R="$HOME/.local/share/wps-live"; H="$R/home"; BIN="$HOME/.local/bin"
if [ "${1:-}" = --uninstall ]; then rm -rf "$R"; rm -f "$BIN/wps-live"; echo "已卸载。做好的 PPT 不受影响。"; exit; fi
[ "$(uname -m)" = x86_64 ] || { echo "目前只支持 x86_64" >&2; exit 1; }
command -v wpp >/dev/null || { echo "没有找到 WPS 演示，请先安装 WPS Office：https://www.wps.cn/product/wpslinux" >&2; exit 1; }
# WPS 接口库只有 Python 3.10 – 3.14 的安装包，系统自带的可能太新，所以挨个找
PY=""
for p in "${PYTHON:-}" python3.14 python3.13 python3.12 python3.11 python3.10 python3 /usr/bin/python3; do
  [ -n "$p" ] && command -v "$p" >/dev/null || continue
  if "$p" -c 'import sys, venv, ensurepip; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 14) else 1)' 2>/dev/null; then PY="$p"; break; fi
done
[ -n "$PY" ] || { echo "需要 Python 3.10 – 3.14（带 venv），例如 Fedora：sudo dnf install python3.14；Ubuntu / Debian：sudo apt install python3-venv" >&2; exit 1; }
mkdir -p "$R" "$BIN" "$H/.config/Kingsoft" "$H/.local/share" "$H/.cache"
[ -x "$R/venv/bin/python" ] || "$PY" -m venv "$R/venv"
"$R/venv/bin/python" -m pip install -q --disable-pip-version-check -r requirements.txt
rm -rf "$R/app"; mkdir -p "$R/app"; cp -r wpslive examples "$R/app/"; rm -rf "$R/app/examples/assets/textures"
# 独立配置：只写必要的几项。整合模式下 WPS 的接口不可用，所以这里用多组件模式
C="$H/.config/Kingsoft/Office.conf"
if [ ! -f "$C" ]; then
  printf '%s\n' '[General]' 'languages=zh_CN' '' '[6.0]' 'wpsoffice\Application%20Settings\AppComponentMode=prome_independ' 'wpsoffice\Application%20Settings\AppComponentModeInstall=prome_independ' > "$C"
  # 自己平时用的 WPS 已经同意过许可协议时，不再重复询问
  if grep -qs 'AcceptedEULA=true' "$HOME/.config/Kingsoft/Office.conf"; then echo 'common\AcceptedEULA=true' >> "$C"; fi
fi
[ -d "$HOME/.local/share/fonts" ] && [ ! -e "$H/.local/share/fonts" ] && ln -s "$HOME/.local/share/fonts" "$H/.local/share/fonts"
[ -d "$HOME/.config/fontconfig" ] && [ ! -e "$H/.config/fontconfig" ] && ln -s "$HOME/.config/fontconfig" "$H/.config/fontconfig"
install -m 755 wps-live "$BIN/wps-live"
echo "已安装到 $R"; "$BIN/wps-live" doctor || true
case ":$PATH:" in *":$BIN:"*) ;; *) echo "提示：$BIN 不在 PATH 里，请加上，或者直接用完整路径运行。";; esac
