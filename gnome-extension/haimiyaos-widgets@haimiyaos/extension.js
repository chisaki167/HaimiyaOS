import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import St from 'gi://St';
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const WEEKDAYS = [
    'Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư',
    'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'
];

export default class HaimiyaWidgetsExtension extends Extension {
    enable() {
        this._container = new St.BoxLayout({
            vertical: true,
            style_class: 'haimiya-container',
            reactive: false,
        });

        // Clock card
        const clockCard = new St.BoxLayout({vertical: true, style_class: 'haimiya-card'});
        this._timeLabel = new St.Label({text: '00:00', style_class: 'haimiya-time'});
        clockCard.add_child(this._timeLabel);
        this._container.add_child(clockCard);

        // Calendar card
        const calCard = new St.BoxLayout({vertical: true, style_class: 'haimiya-card'});
        this._dayLabel = new St.Label({text: '1', style_class: 'haimiya-date-day'});
        this._subLabel = new St.Label({text: 'Tháng 1', style_class: 'haimiya-date-sub'});
        calCard.add_child(this._dayLabel);
        calCard.add_child(this._subLabel);
        this._container.add_child(calCard);

        // RAM card (no CPU)
        const ramCard = new St.BoxLayout({vertical: true, style_class: 'haimiya-card'});
        const ramRow = new St.BoxLayout({style_class: 'haimiya-ram-row'});
        ramRow.add_child(new St.Label({text: 'RAM', x_expand: true}));
        this._ramVal = new St.Label({text: '0%'});
        ramRow.add_child(this._ramVal);
        ramCard.add_child(ramRow);

        this._barBg = new St.Widget({style_class: 'haimiya-bar-bg', x_expand: true});
        this._barFill = new St.Widget({style_class: 'haimiya-bar-fill'});
        this._barBg.add_child(this._barFill);
        ramCard.add_child(this._barBg);
        this._container.add_child(ramCard);

        // Position at top-left of primary monitor
        const monitor = Main.layoutManager.primaryMonitor;
        if (monitor) {
            this._container.set_position(monitor.x, monitor.y + 40);
        }

        // Add directly to desktop background layer (never covers apps)
        Main.layoutManager._backgroundGroup.add_child(this._container);

        this._update();
        this._timerId = GLib.timeout_add_seconds(GLib.PRIORITY_LOW, 10, () => {
            this._update();
            return GLib.SOURCE_CONTINUE;
        });
    }

    _getRamPercent() {
        try {
            const [ok, bytes] = GLib.file_get_contents('/proc/meminfo');
            if (!ok) return 0;
            const text = new TextDecoder().decode(bytes);
            let total = 0, avail = 0;
            for (const line of text.split('\n')) {
                if (line.startsWith('MemTotal:')) total = parseInt(line.split(/\s+/)[1], 10);
                else if (line.startsWith('MemAvailable:')) avail = parseInt(line.split(/\s+/)[1], 10);
            }
            if (total > 0) return Math.round(((total - avail) / total) * 100);
        } catch (e) {}
        return 0;
    }

    _update() {
        const now = GLib.DateTime.new_now_local();
        this._timeLabel.set_text(now.format('%H:%M'));
        this._dayLabel.set_text(String(now.get_day_of_month()));
        const wday = now.get_day_of_week() % 7;
        this._subLabel.set_text(`${WEEKDAYS[wday]}, Tháng ${now.get_month()}`);

        const ram = this._getRamPercent();
        this._ramVal.set_text(`${ram}%`);
        const bgWidth = this._barBg.get_width() || 170;
        this._barFill.set_width(Math.round((bgWidth * ram) / 100));
    }

    disable() {
        if (this._timerId) {
            GLib.source_remove(this._timerId);
            this._timerId = null;
        }
        if (this._container) {
            this._container.destroy();
            this._container = null;
        }
    }
}
