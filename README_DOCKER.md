# Hướng dẫn đóng gói và chạy YOLO Dataset Toolkit bằng Docker

Tài liệu này hướng dẫn cách đóng gói và chạy ứng dụng **YOLO Dataset & Labeling Toolkit (YoloDLT)** thông qua Docker. 

Vì đây là một ứng dụng đồ họa (GUI) sử dụng Tkinter và OpenCV, chương trình đã được cấu hình đi kèm với **noVNC** (giao diện màn hình máy tính ảo hiển thị trực tiếp trên trình duyệt Web). Bạn có thể dễ dàng chạy ứng dụng trên bất kỳ hệ điều hành nào (Windows, Linux, macOS) mà không cần cài đặt Python hay thư viện đồ họa nào trên máy thật.

---

## 📌 Các tính năng chính của Docker container này:
- **Tích hợp noVNC:** Hiển thị toàn bộ giao diện Tkinter và các cửa sổ vẽ OpenCV (cv2.imshow) ngay trên trình duyệt web tại địa chỉ `http://localhost:8080`.
- **Mount ổ đĩa trực tiếp:** Cho phép gắn kết thư mục ảnh/nhãn ở máy thật vào container để xử lý trực tiếp, lưu kết quả trực tiếp ra máy thật mà không bị mất dữ liệu khi tắt container.
- **Tính di động cực cao:** Chỉ cần một câu lệnh để khởi động trên bất kỳ máy tính nào có cài đặt Docker.

---

## 🛠️ Yêu cầu chuẩn bị
Máy tính của bạn cần được cài đặt sẵn:
- **Docker Desktop** (cho Windows/macOS) hoặc **Docker Engine** (cho Linux).
- *Khuyên dùng:* Cài đặt thêm **Docker Compose** (được tích hợp sẵn trong Docker Desktop).

---

## 🚀 Cách 1: Sử dụng Docker Compose (Khuyên dùng - Tiện lợi nhất)

Docker Compose đã được thiết lập sẵn trong file `docker-compose.yml` để tự động ánh xạ cổng và gắn kết thư mục datasets/models.

### 1. Chuẩn bị thư mục dữ liệu ở máy thật
Tạo các thư mục sau tại cùng cấp thư mục chứa file `docker-compose.yml` trên máy thật của bạn (hoặc thay đổi đường dẫn ánh xạ trong file `docker-compose.yml`):
- `datasets/` : Thư mục chứa ảnh và nhãn của bạn.
- `models/` : Thư mục chứa các file mô hình YOLO `.pt` (ví dụ: `yolov8s-world.pt`, `yolo11s.pt`).

### 2. Khởi động ứng dụng
Mở terminal tại thư mục chứa mã nguồn dự án và chạy lệnh:
```bash
docker-compose up --build
```
*Lệnh này sẽ tự động tải các package cần thiết, build image đồ họa và chạy container lên.*

### 3. Truy cập ứng dụng
Sau khi terminal xuất hiện thông báo khởi động thành công, hãy mở trình duyệt web (Chrome, Edge, Firefox,...) trên máy tính của bạn và truy cập địa chỉ:
👉 **[http://localhost:8080](http://localhost:8080)**

Tại giao diện noVNC hiện ra, nhấn **Connect** (hoặc nó sẽ tự động kết nối). Bạn sẽ nhìn thấy màn hình ứng dụng YOLO Dataset Toolkit chạy trực quan!

---

## 🐳 Cách 2: Sử dụng lệnh Docker CLI truyền thống

Nếu không sử dụng Docker Compose, bạn có thể build và run bằng các lệnh sau:

### 1. Biên dịch Docker Image
```bash
docker build -t yolo-dataset-toolkit .
```

### 2. Chạy Docker Container
Thay thế `C:\duong\dan\chua\dataset` bằng đường dẫn thực tế chứa thư mục ảnh và nhãn của bạn trên máy thật:
```bash
docker run -d \
  -p 8080:8080 \
  -p 5900:5900 \
  -v "C:\duong\dan\chua\dataset:/app/datasets" \
  --name yolo-toolkit-container \
  yolo-dataset-toolkit
```
*Trong đó:*
- `-p 8080:8080`: Ánh xạ cổng giao diện Web noVNC.
- `-v "đường-dẫn-máy-thật:/app/datasets"`: Gắn kết thư mục ảnh/nhãn trên máy thật vào thư mục `/app/datasets` của container để thao tác.

---

## ⚡ Hướng dẫn cấu hình đường dẫn thư mục trong giao diện Web

Khi chạy bằng Docker:
- Thư mục làm việc mặc định trong container là `/app`.
- Các file ảnh và nhãn của bạn sẽ nằm ở đường dẫn: **`/app/datasets`** (nếu bạn dùng tính năng volume mount như hướng dẫn trên).
- Khi chọn thư mục trên giao diện phần mềm (nút "Duyệt..." hoặc gõ tay), hãy chọn đường dẫn tương đối hoặc tuyệt đối bên trong container như:
  - Thư mục Ảnh: `/app/datasets/images/train`
  - Thư mục Nhãn: `/app/datasets/labels/train`

---

## 🖥️ Hướng dẫn nâng cao: Chạy với GPU NVIDIA (Tăng tốc độ nhận diện YOLO)

Mặc định, cấu hình Dockerfile ở trên chạy bằng CPU để đảm bảo chạy được trên mọi máy tính (kể cả máy không có card màn hình rời). Nếu máy tính của bạn chạy Linux/Windows có card đồ họa **NVIDIA** và bạn muốn tăng tốc độ nhận dạng bằng GPU, hãy làm theo hướng dẫn sau:

1. **Cài đặt NVIDIA Container Toolkit** trên máy thật để Docker có thể giao tiếp với GPU.
2. Sửa lại dòng cài đặt thư viện Python trong file `Dockerfile` để cài đặt PyTorch hỗ trợ CUDA (GPU):
   ```dockerfile
   # Sửa dòng RUN pip install trong Dockerfile thành:
   RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   RUN pip install --no-cache-dir -r requirements.txt
   ```
3. Khi khởi động container bằng lệnh CLI, thêm cờ `--gpus all`:
   ```bash
   docker run --gpus all -d -p 8080:8080 -v ...
   ```
   *Hoặc nếu dùng docker-compose, bổ sung cấu hình deploy GPU:*
   ```yaml
   deploy:
     resources:
       reservations:
         devices:
           - driver: nvidia
             count: all
             capabilities: [gpu]
   ```
