#!/usr/bin/env python3
import os
os.environ["WEBKIT_DISABLE_COMPOSITING_MODE"] = "1"
import json
import time
import base64
import subprocess
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
try:
    gi.require_version("WebKit2", "4.0")
except ValueError:
    try:
        gi.require_version("WebKit2", "4.1")
    except ValueError:
        pass
from gi.repository import Gtk, Gdk, WebKit2, GLib

ASSETS_DIR = os.path.expanduser("~/.local/share/anime-desktop/assets")


def load_data_uri(basenames):
    for filename in basenames:
        path = os.path.join(ASSETS_DIR, filename)
        if os.path.exists(path):
            try:
                with open(path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                mime = "image/png" if filename.endswith(".png") else "image/jpeg"
                return f"data:{mime};base64,{b64}"
            except Exception:
                pass
    return ""


CLOCK_IMG = load_data_uri(["clock_card.jpg", "clock_card.png"])
CHIBI_IMG = load_data_uri(["chibi_sticker.jpg", "chibi_sticker.png"])

_prev_idle = 0
_prev_total = 0


def get_cpu_percent():
    global _prev_idle, _prev_total
    try:
        with open("/proc/stat", "r") as f:
            line = f.readline()
        parts = [int(x) for x in line.split()[1:]]
        idle = parts[3] + (parts[4] if len(parts) > 4 else 0)
        total = sum(parts)
        diff_idle = idle - _prev_idle
        diff_total = total - _prev_total
        _prev_idle, _prev_total = idle, total
        if diff_total == 0:
            return 0
        return round(100.0 * (1.0 - diff_idle / diff_total))
    except Exception:
        return 0


def get_ram_percent():
    try:
        mem = {}
        with open("/proc/meminfo", "r") as f:
            for line in f:
                k, v = line.split(":", 1)
                mem[k.strip()] = int(v.strip().split()[0])
        total = mem.get("MemTotal", 1)
        avail = mem.get("MemAvailable", mem.get("MemFree", 0))
        return round(100.0 * (total - avail) / total)
    except Exception:
        return 0


def get_media_info():
    try:
        out = subprocess.check_output(
            ["playerctl", "metadata", "--format", "{{status}}|{{title}}|{{artist}}"],
            stderr=subprocess.DEVNULL,
            timeout=1,
        ).decode().strip()
        parts = out.split("|", 2)
        status = parts[0] if len(parts) > 0 else ""
        title = parts[1] if len(parts) > 1 and parts[1] else "No Media"
        artist = parts[2] if len(parts) > 2 and parts[2] else "Ready"
        return {
            "playing": status == "Playing",
            "title": title,
            "artist": artist,
        }
    except Exception:
        return {"playing": False, "title": "Chưa phát nhạc", "artist": "Mở Spotify / Trình duyệt"}


HTML_TEMPLATE = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
  html, body {{
    width: 100vw;
    height: 100vh;
    background: transparent !important;
    overflow: hidden;
    font-family: 'Ubuntu', 'Noto Sans', sans-serif;
    color: #0f172a;
  }}

  /* Liquid Glass Mixin (Clean Airy Glass, Zero Outer Halo) */
  .liquid-glass {{
    position: relative;
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.45), rgba(255, 255, 255, 0.18));
    backdrop-filter: blur(24px) saturate(180%);
    border: 1.5px solid rgba(255, 255, 255, 0.78);
    box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.92);
    transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
    animation: fadeSlideIn 0.7s cubic-bezier(0.22, 1, 0.36, 1) both;
  }}
  .liquid-glass:hover {{
    transform: translateY(-2px);
  }}
  @keyframes fadeSlideIn {{
    from {{ opacity: 0; transform: translateY(12px) scale(0.97); }}
    to {{ opacity: 1; transform: translateY(0) scale(1); }}
  }}

  /* Left Column */
  .left-col {{
    position: absolute;
    top: 38px;
    left: 28px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    width: 245px;
  }}

  .clock-card {{
    position: relative;
    width: 215px;
    height: 270px;
    border-radius: 24px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}
  .clock-card img {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.92;
  }}
  .clock-digits {{
    position: relative;
    z-index: 2;
    font-size: 94px;
    font-weight: 800;
    line-height: 0.86;
    letter-spacing: -4px;
    color: rgba(255, 255, 255, 0.95);
    -webkit-text-stroke: 2.5px rgba(20, 28, 45, 0.8);
    text-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    text-align: center;
  }}

  .card {{
    border-radius: 20px;
    padding: 13px 15px;
  }}

  /* Media Player */
  .media-row {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .media-art {{
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, #60a5fa, #c084fc);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    color: #fff;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(96, 165, 250, 0.35);
  }}
  .media-info {{
    flex: 1;
    min-width: 0;
  }}
  .media-title {{
    font-size: 13px;
    font-weight: 700;
    color: #0f172a;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .media-sub {{
    font-size: 11px;
    color: #334155;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .media-controls {{
    display: flex;
    justify-content: center;
    gap: 14px;
    margin-top: 9px;
  }}
  .media-btn {{
    background: rgba(255, 255, 255, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.7);
    border-radius: 50%;
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    cursor: pointer;
    color: #0f172a;
  }}
  .media-btn:hover {{
    background: rgba(255, 255, 255, 0.75);
  }}

  /* System Bars */
  .sys-row {{
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    font-weight: 700;
    margin-bottom: 5px;
    color: #1e293b;
  }}
  .bar-bg {{
    width: 100%;
    height: 6px;
    background: rgba(15, 23, 42, 0.14);
    border-radius: 99px;
    overflow: hidden;
    margin-bottom: 8px;
  }}
  .bar-fill {{
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, #3b82f6, #8b5cf6);
    transition: width 0.5s ease;
  }}

  /* Right Column */
  .right-col {{
    position: absolute;
    top: 38px;
    right: 28px;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 12px;
    width: 220px;
  }}

  .chibi-wrap {{
    width: 145px;
    height: 145px;
    border-radius: 24px;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .chibi-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
  }}

  /* Analog Clock */
  .analog-card {{
    width: 165px;
    height: 165px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 8px;
  }}
  .analog-svg {{
    width: 100%;
    height: 100%;
    filter: drop-shadow(0 2px 6px rgba(15, 23, 42, 0.18));
  }}

  .calendar-card {{
    width: 215px;
    border-radius: 22px;
    padding: 14px 16px;
  }}
  .cal-top {{
    display: flex;
    align-items: baseline;
    gap: 10px;
  }}
  .cal-day {{
    font-size: 38px;
    font-weight: 800;
    color: #ef4444;
    line-height: 1;
  }}
  .cal-month {{
    font-size: 15px;
    font-weight: 700;
    color: #1e293b;
  }}
  .cal-weekday {{
    font-size: 12px;
    color: #475569;
    margin-top: 3px;
    margin-bottom: 10px;
  }}
  .week-strip {{
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    font-weight: 600;
    color: #475569;
  }}
  .week-day {{
    width: 22px;
    height: 22px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
  }}
  .week-day.active {{
    background: #ef4444;
    color: #fff;
  }}
</style>
</head>
<body>
  <div class="left-col">
    <div class="clock-card liquid-glass">
      <img src="{CLOCK_IMG}" alt="clock-bg" onerror="this.style.display='none'">
      <div class="clock-digits">
        <div id="hh">12</div>
        <div id="mm">00</div>
      </div>
    </div>

    <div class="card liquid-glass">
      <div class="media-row">
        <div class="media-art">♪</div>
        <div class="media-info">
          <div class="media-title" id="m-title">Chưa phát nhạc</div>
          <div class="media-sub" id="m-artist">Mở Spotify / Trình duyệt</div>
        </div>
      </div>
      <div class="media-controls">
        <button class="media-btn" onclick="sendAction('prev')">⏮</button>
        <button class="media-btn" id="m-play" onclick="sendAction('playpause')">▶</button>
        <button class="media-btn" onclick="sendAction('next')">⏭</button>
      </div>
    </div>

    <div class="card liquid-glass">
      <div class="sys-row"><span>CPU</span><span id="cpu-val">0%</span></div>
      <div class="bar-bg"><div class="bar-fill" id="cpu-bar" style="width: 0%"></div></div>
      <div class="sys-row"><span>RAM</span><span id="ram-val">0%</span></div>
      <div class="bar-bg" style="margin-bottom:0"><div class="bar-fill" id="ram-bar" style="width: 0%"></div></div>
    </div>
  </div>

  <div class="right-col">
    <div class="chibi-wrap liquid-glass">
      <img src="{CHIBI_IMG}" alt="chibi" onerror="this.style.display='none'">
    </div>

    <div class="calendar-card liquid-glass">
      <div class="cal-top">
        <div class="cal-day" id="cal-day">24</div>
        <div class="cal-month" id="cal-month">Tháng 12</div>
      </div>
      <div class="cal-weekday" id="cal-weekday">Thứ Năm</div>
      <div class="week-strip" id="week-strip"></div>
    </div>

    <div class="analog-card liquid-glass">
      <svg class="analog-svg" viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="46" fill="rgba(255,255,255,0.18)" stroke="rgba(255,255,255,0.7)" stroke-width="1.5"/>
        <g stroke="rgba(15,23,42,0.7)" stroke-linecap="round">
          <line x1="50" y1="8" x2="50" y2="14" stroke-width="2"/>
          <line x1="50" y1="86" x2="50" y2="92" stroke-width="2"/>
          <line x1="8" y1="50" x2="14" y2="50" stroke-width="2"/>
          <line x1="86" y1="50" x2="92" y2="50" stroke-width="2"/>
        </g>
        <line id="hand-hour" x1="50" y1="50" x2="50" y2="26" stroke="#0f172a" stroke-width="3.2" stroke-linecap="round"/>
        <line id="hand-min" x1="50" y1="50" x2="50" y2="16" stroke="#1e293b" stroke-width="2.2" stroke-linecap="round"/>
        <line id="hand-sec" x1="50" y1="56" x2="50" y2="13" stroke="#ef4444" stroke-width="1.3" stroke-linecap="round"/>
        <circle cx="50" cy="50" r="3" fill="#ef4444"/>
      </svg>
    </div>
  </div>

  <script>
    function sendAction(cmd) {{
      if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.action) {{
        window.webkit.messageHandlers.action.postMessage(cmd);
      }}
    }}

    function updateStats(data) {{
      document.getElementById('hh').textContent = data.hh;
      document.getElementById('mm').textContent = data.mm;
      document.getElementById('cpu-val').textContent = data.cpu + '%';
      document.getElementById('cpu-bar').style.width = data.cpu + '%';
      document.getElementById('ram-val').textContent = data.ram + '%';
      document.getElementById('ram-bar').style.width = data.ram + '%';
      document.getElementById('cal-day').textContent = data.day;
      document.getElementById('cal-month').textContent = 'Tháng ' + data.month;
      document.getElementById('cal-weekday').textContent = data.weekday;
      document.getElementById('m-title').textContent = data.media.title;
      document.getElementById('m-artist').textContent = data.media.artist;
      document.getElementById('m-play').textContent = data.media.playing ? '⏸' : '▶';

      const labels = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
      const strip = document.getElementById('week-strip');
      strip.innerHTML = labels.map((l, idx) =>
        `<div class="week-day ${{idx === data.wday ? 'active' : ''}}">${{l}}</div>`
      ).join('');

      const sDeg = data.sec * 6;
      const mDeg = data.min * 6 + data.sec * 0.1;
      const hDeg = (data.hour % 12) * 30 + data.min * 0.5;
      document.getElementById('hand-sec').setAttribute('transform', `rotate(${{sDeg}} 50 50)`);
      document.getElementById('hand-min').setAttribute('transform', `rotate(${{mDeg}} 50 50)`);
      document.getElementById('hand-hour').setAttribute('transform', `rotate(${{hDeg}} 50 50)`);
    }}
  </script>
</body>
</html>
"""


class DesktopWidgets(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("HaimiyaOS Widgets")
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        # Sử dụng DOCK hoặc UTILITY thay vì DESKTOP thuần để các Window Manager hiện trên lớp nền desktop mà không bị Mutter/GNOME Shell che khuất hoàn toàn
        self.set_type_hint(Gdk.WindowTypeHint.DOCK)
        self.set_keep_below(True)
        self.stick()

        # Cho phép tương tác chuột
        self.set_accept_focus(True)
        self.add_events(Gdk.EventMask.ALL_EVENTS_MASK)

        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.set_visual(visual)
        self.set_app_paintable(True)

        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        geom = monitor.get_geometry()
        self.move(geom.x, geom.y)
        self.resize(geom.width, geom.height)

        ucm = WebKit2.UserContentManager()
        ucm.register_script_message_handler("action")
        ucm.connect("script-message-received::action", self.on_action)

        self.webview = WebKit2.WebView.new_with_user_content_manager(ucm)
        self.webview.set_background_color(Gdk.RGBA(0, 0, 0, 0))
        settings = self.webview.get_settings()
        settings.set_allow_file_access_from_file_urls(True)
        self.webview.load_html(HTML_TEMPLATE, "file:///")

        self.add(self.webview)
        self.show_all()

        GLib.timeout_add_seconds(1, self.push_stats)
        GLib.idle_add(self.push_stats)

    def on_action(self, manager, message):
        cmd = message.get_js_value().to_string()
        mapping = {
            "playpause": ["playerctl", "play-pause"],
            "next": ["playerctl", "next"],
            "prev": ["playerctl", "previous"],
        }
        if cmd in mapping:
            subprocess.Popen(mapping[cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            GLib.timeout_add(300, self.push_stats)

    def push_stats(self):
        now = time.localtime()
        weekdays = [
            "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm",
            "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"
        ]
        payload = {
            "hh": f"{now.tm_hour:02d}",
            "mm": f"{now.tm_min:02d}",
            "hour": now.tm_hour,
            "min": now.tm_min,
            "sec": now.tm_sec,
            "day": str(now.tm_mday),
            "month": str(now.tm_mon),
            "wday": now.tm_wday,
            "weekday": weekdays[now.tm_wday],
            "cpu": get_cpu_percent(),
            "ram": get_ram_percent(),
            "media": get_media_info(),
        }
        js = f"if (typeof updateStats === 'function') updateStats({json.dumps(payload)});"
        self.webview.evaluate_javascript(js, -1, None, None, None, None, None)
        return True


if __name__ == "__main__":
    print("Starting DesktopWidgets...")
    win = DesktopWidgets()
    print("Window initialized successfully.")
    win.connect("destroy", Gtk.main_quit)
    Gtk.main()
