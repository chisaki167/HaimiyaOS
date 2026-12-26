#!/usr/bin/env bash
set -e

echo "==> Uninstalling HaimiyaOS widgets service..."
systemctl --user disable --now anime-widgets.service 2>/dev/null || true
rm -f "$HOME/.config/systemd/user/anime-widgets.service"
systemctl --user daemon-reload

echo "==> Restoring window buttons to right..."
gsettings set org.gnome.desktop.wm.preferences button-layout ':minimize,maximize,close'

echo "==> Done. Assets in ~/.local/share/anime-desktop were kept for safety."
