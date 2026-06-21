# Sử dụng Python 3.11-slim làm nền tảng
FROM python:3.11-slim

# Thiết lập biến môi trường tránh việc Python đệm log (để xem log real-time tốt hơn) và tránh tương tác khi cài đặt
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Cài đặt các thư viện hệ thống cần thiết cho Tkinter, OpenCV, Xvfb, VNC và noVNC
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb \
    x11vnc \
    fluxbox \
    novnc \
    websockify \
    python3-tk \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libgomp1 \
    bash \
    procps \
    && rm -rf /var/lib/apt/lists/*

# Thiết lập thư mục làm việc chính trong container
WORKDIR /app

# Copy file requirements và cài đặt các thư viện Python trước để tối ưu hóa Docker Cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Sao chép toàn bộ mã nguồn ứng dụng vào container
COPY . .

# Expose cổng 8080 (cổng của giao diện web noVNC) và 5900 (cổng VNC truyền thống nếu dùng phần mềm VNC Viewer)
EXPOSE 8080
EXPOSE 5900

# Đảm bảo phân quyền thực thi cho file entrypoint
RUN chmod +x entrypoint.sh

# Chạy entrypoint script khi container khởi động
ENTRYPOINT ["./entrypoint.sh"]
