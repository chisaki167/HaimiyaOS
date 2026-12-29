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

DESKTOP_ENV="$(echo "${XDG_CURRENT_DESKTOP:-}" | tr '[:upper:]' '[:lower:]')"

if echo "$DESKTOP_ENV" | grep -qE "xfce"; then
  echo "==> Detected XFCE (X11). Applying XFCE configuration..."
  if command -v xfconf-query >/dev/null 2>&1; then
    xfconf-query -c xfwm4 -p /general/button_layout -s "CMH|O" 2>/dev/null || true
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -s "whiteglass" 2>/dev/null || true
    xfconf-query -c xsettings -p /Net/ThemeName -s "WhiteSur-Light" 2>/dev/null || true
    if [ -f "$INSTALL_DIR/assets/wallpaper.png" ]; then
      for prop in $(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep "last-image$"); do
        xfconf-query -c xfce4-desktop -p "$prop" -s "$INSTALL_DIR/assets/wallpaper.png" 2>/dev/null || true
      done
    fi
  fi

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
else
  echo "==> Detected GNOME. Applying GNOME configuration..."
  # Set wallpaper
  if [ -f "$INSTALL_DIR/assets/wallpaper.png" ]; then
    gsettings set org.gnome.desktop.background picture-uri "file://$INSTALL_DIR/assets/wallpaper.png"
    gsettings set org.gnome.desktop.background picture-uri-dark "file://$INSTALL_DIR/assets/wallpaper.png"
  fi

  # Window buttons on the left (macOS style) & current cursor/GTK theme
  gsettings set org.gnome.desktop.wm.preferences button-layout 'close,minimize,maximize:'
  gsettings set org.gnome.desktop.interface cursor-theme 'whiteglass'
  gsettings set org.gnome.desktop.interface gtk-theme 'WhiteSur-Light'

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

  # Install GNOME Shell desktop widgets extension (background layer, Wayland & X11 safe)
  EXT_DIR="$HOME/.local/share/gnome-shell/extensions/haimiyaos-widgets@haimiyaos"
  if [ -d "$SCRIPT_DIR/gnome-extension/haimiyaos-widgets@haimiyaos" ]; then
    mkdir -p "$HOME/.local/share/gnome-shell/extensions"
    rm -rf "$EXT_DIR"
    cp -r "$SCRIPT_DIR/gnome-extension/haimiyaos-widgets@haimiyaos" "$EXT_DIR"
    gnome-extensions enable haimiyaos-widgets@haimiyaos 2>/dev/null || true
  fi

  # Disable legacy standalone widget service if present
  systemctl --user disable --now anime-widgets.service 2>/dev/null || true
fi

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

echo "==> Done! HaimiyaOS is now active. (Log out & log back in if widgets don't appear immediately.)"
