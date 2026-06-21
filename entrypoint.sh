#!/bin/bash
set -e

# Thiết lập Display Server ảo
export DISPLAY=:99

# 1. Khởi động Xvfb (Virtual Frame Buffer) ở chế độ phân giải 1280x800, 24-bit màu
Xvfb :99 -screen 0 1280x800x24 &
sleep 1

# 2. Khởi động Trình quản lý cửa sổ Fluxbox để hỗ trợ kéo thả, di chuyển cửa sổ GUI
fluxbox &
sleep 1

# 3. Khởi động VNC Server (không đặt mật khẩu để dễ truy cập cá nhân nội bộ)
x11vnc -display :99 -forever -shared -nopw -rfbport 5900 &
sleep 1

# 4. Tạo đường dẫn mặc định index.html trỏ tới vnc.html của noVNC để truy cập trực tiếp
ln -sf /usr/share/novnc/vnc.html /usr/share/novnc/index.html

# 5. Khởi động websockify để proxy từ cổng VNC 5900 sang HTTP port 8080 (noVNC client)
websockify --web=/usr/share/novnc/ 8080 localhost:5900 &
sleep 1

echo "=========================================================================="
echo "🚀 Ứng dụng YOLO Dataset & Labeling Toolkit (YoloDLT) đã khởi chạy trong Docker!"
echo "👉 Hãy mở trình duyệt trên máy tính và truy cập: http://localhost:8080"
echo "=========================================================================="

# 6. Khởi động ứng dụng Python chính
python YoloDatasetToolkit.py
