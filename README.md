# HaimiyaOS — Liquid Glass Anime Desktop (Zorin OS / GNOME)

Giao diện desktop phong cách **Liquid Glass** lấy cảm hứng từ **Mio Hamiya**, chạy trên **Zorin OS 17.x (GNOME / X11)** mà không cần cài đặt thêm desktop environment mới và **không ảnh hưởng dữ liệu người dùng**.

## ✨ Tính năng chính

- **Liquid Glass Widgets** (`widgets.py` — GTK3 + WebKit2 trong suốt):
  - **Đồng hồ số cỡ lớn** trên thẻ ảnh anime (`clock_card.jpg`).
  - **Trình phát nhạc (MPRIS / `playerctl`)**: hiển thị bài hát đang phát và điều khiển **Prev / Play-Pause / Next** trực tiếp.
  - **Theo dõi hệ thống**: thanh đo **CPU** và **RAM** theo thời gian thực.
  - **Sticker Chibi** (`chibi_sticker.jpg`) + **Lịch tiếng Việt** (ngày, thứ, dải ngày `T2–CN`).
- **Dock nổi Liquid Glass** (`dash-to-dock`):
  - Căn giữa phía dưới, nền kính trắng mờ (`rgba(255, 255, 255, 0.22)`).
  - Tự động ẩn (`intellihide` + `autohide`) để các phần mềm sử dụng **toàn màn hình**.
- **Nút điều khiển cửa sổ bên trái** (`close,minimize,maximize:`).
- **Tự động khởi chạy** qua `systemd --user` (`anime-widgets.service`).

## 📁 Cấu trúc thư mục

```text
HaimiyaOS/
├── assets/
│   ├── wallpaper.png       # Hình nền chính Mio Hamiya
│   ├── clock_card.jpg      # Ảnh nền thẻ đồng hồ
│   └── chibi_sticker.jpg   # Sticker chibi góc phải
├── widgets.py              # Ứng dụng widget màn hình nền (GTK3 + WebKit2)
├── install.sh              # Script cài đặt tự động
├── uninstall.sh            # Script gỡ cài đặt & khôi phục nút cửa sổ
└── README.md
```

## 🚀 Cài đặt nhanh

```bash
git clone <repo-url>
cd HaimiyaOS
chmod +x install.sh uninstall.sh
./install.sh
```

## 🔧 Yêu cầu hệ thống

- **OS**: Zorin OS 17 / Ubuntu 22.04+ (GNOME Shell trên X11)
- **Python 3** với `python3-gi`, `gir1.2-gtk-3.0`, `gir1.2-webkit2-4.0` (có sẵn trên Zorin OS)
- **Tùy chọn**: `playerctl` để điều khiển nhạc trên widget (`sudo apt install playerctl`)

## 🗑️ Gỡ cài đặt

```bash
./uninstall.sh
```
