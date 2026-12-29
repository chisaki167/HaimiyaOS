#!/usr/bin/env bash
set -e

INSTALL_DIR="$HOME/.local/share/anime-desktop"
SERVICE_DIR="$HOME/.config/systemd/user"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Installing HaimiyaOS Liquid Glass Desktop..."

mkdir -p "$INSTALL_DIR/assets" "$SERVICE_DIR"
if [ -d "$SCRIPT_DIR/assets" ]; then
  cp -r "$SCRIPT_DIR/assets/"* "$INSTALL_DIR/assets/"
fi
cp "$SCRIPT_DIR/widgets.py" "$INSTALL_DIR/widgets.py"
chmod +x "$INSTALL_DIR/widgets.py"

# Set wallpaper
if [ -f "$INSTALL_DIR/assets/wallpaper.png" ]; then
  gsettings set org.gnome.desktop.background picture-uri "file://$INSTALL_DIR/assets/wallpaper.png"
  gsettings set org.gnome.desktop.background picture-uri-dark "file://$INSTALL_DIR/assets/wallpaper.png"
fi

# Window buttons on the left (macOS style)
gsettings set org.gnome.desktop.wm.preferences button-layout 'close,minimize,maximize:'

# Auto setup 8GB Swap RAM (if not exists)
if ! swapon --show | grep -q "/swapfile"; then
  echo "==> Setting up 8GB Swap RAM..."
  sudo fallocate -l 8G /swapfile || sudo dd if=/dev/zero of=/swapfile bs=1M count=8192
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  if ! grep -q "/swapfile" /etc/fstab; then
    echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
  fi
fi

# Liquid Glass centered auto-hide dock (dash-to-dock)
dconf write /org/gnome/shell/extensions/dash-to-dock/dock-position "'BOTTOM'"
dconf write /org/gnome/shell/extensions/dash-to-dock/extend-height false
dconf write /org/gnome/shell/extensions/dash-to-dock/dock-fixed false
dconf write /org/gnome/shell/extensions/dash-to-dock/intellihide true
dconf write /org/gnome/shell/extensions/dash-to-dock/autohide true
dconf write /org/gnome/shell/extensions/dash-to-dock/transparency-mode "'FIXED'"
dconf write /org/gnome/shell/extensions/dash-to-dock/custom-background-color true
dconf write /org/gnome/shell/extensions/dash-to-dock/background-color "'rgb(255, 255, 255)'"
dconf write /org/gnome/shell/extensions/dash-to-dock/background-opacity 0.22
dconf write /org/gnome/shell/extensions/dash-to-dock/dash-max-icon-size 40
dconf write /org/gnome/shell/extensions/dash-to-dock/show-trash false
dconf write /org/gnome/shell/extensions/dash-to-dock/show-mounts false

# Install & enable systemd user service
cat > "$SERVICE_DIR/anime-widgets.service" <<EOF
[Unit]
Description=HaimiyaOS Liquid Glass Desktop Widgets
After=graphical-session.target

[Service]
Type=simple
Environment=DISPLAY=:0
ExecStart=/usr/bin/python3 $INSTALL_DIR/widgets.py
Restart=always
RestartSec=5
CPUSchedulingPolicy=other
Nice=10

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now anime-widgets.service

echo "==> Done! HaimiyaOS is now active."
