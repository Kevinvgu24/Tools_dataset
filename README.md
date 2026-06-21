# YOLO Dataset & Labeling Toolkit (YoloDLT)

**YOLO Dataset & Labeling Toolkit (YoloDLT)** là một ứng dụng Desktop GUI chuyên nghiệp, trực quan, hợp nhất toàn bộ các công cụ tiền xử lý dữ liệu, tự động gán nhãn, làm sạch, lọc thông minh và chuẩn bị huấn luyện mô hình YOLO vào một giao diện tập trung duy nhất.

Ứng dụng được thiết kế trên giao diện tối (Dark Mode) tối ưu hóa trải nghiệm người dùng, hỗ trợ đa luồng (multi-threading) giúp chạy các tác vụ nặng mà không gây đơ ứng dụng, đồng thời tích hợp Console log trực quan thời gian thực.

---

## 🌟 Các chức năng chính

Bộ công cụ được chia làm 5 nhóm chức năng chính phục vụ toàn bộ vòng đời chuẩn bị dataset YOLO:

### 1. Gán nhãn & Kiểm tra nhãn (Labeling & Inspection)
*   **Auto Label (YOLO):** Tải tự động mô hình YOLO Pre-trained (`.pt`) chạy quét toàn bộ thư mục ảnh nguồn để tự động tạo nhãn tọa độ YOLO chuẩn (`.txt`).
*   **Check & Draw Labels (OpenCV Viewer):** Trình xem nhãn đồ họa trực quan tích hợp. Vẽ trực tiếp các bounding box đè lên ảnh. Hỗ trợ thao tác nhanh qua phím tắt:
    *   `D`: Sang ảnh tiếp theo.
    *   `A`: Quay lại ảnh trước.
    *   `C`: Sao chép đồng thời ảnh + file nhãn hiện tại sang thư mục khác (dùng để lọc nhanh).
    *   `Q`: Thoát chế độ xem.
*   **Dọn Ảnh Lỗi Auto-Label:** Phát hiện nhanh các hình ảnh không nhận diện được vật thể (hoặc file nhãn rỗng size = 0), di chuyển chúng sang thư mục cách ly để xử lý thủ công.
*   **Kiểm tra Class ID:** Quét hàng loạt nhãn để lọc ra những ảnh có chứa ID lớp khác `0` (phù hợp với tập dữ liệu phát hiện 1 lớp duy nhất như khuôn mặt).
*   **Lọc ảnh nhiều nhãn (Multi-Label):** Lọc và copy những bộ ảnh có số lượng bounding box lớn hơn ngưỡng chỉ định (Ví dụ: lọc những ảnh có trên 2 khuôn mặt).
*   **Trích xuất Dataset theo ID:** Đọc một file danh sách mã số (ví dụ: `1`, `2`, `3`) để tìm và copy ảnh/nhãn tương ứng (`face_00001.jpg`, `face_00001.txt`) sang thư mục đích.

### 2. Dọn dẹp & Đồng bộ tên (Dataset Sanitization)
*   **Đổi tên hàng loạt (Batch Rename):** Đồng bộ tên toàn bộ file ảnh trong thư mục theo định dạng chuẩn (ví dụ: `face_00001.jpg`, `face_00002.png`,...). Chương trình đổi tên thông qua cơ chế đệm trung gian tránh ghi đè dữ liệu cực kỳ an toàn.
*   **Đổi tên nhãn Label Studio:** Label Studio thường sinh ra nhãn chứa tiền tố mã băm ngẫu nhiên (ví dụ: `a3f5c-face_00001.txt`). Công cụ này quét sạch mã thừa đưa về tên chuẩn (`face_00001.txt`).
*   **Quét & Xóa Box trùng nhau (Overlap Scanner):** Tính toán chỉ số đè nhau **IoU (Intersection over Union)** giữa các box trong cùng một ảnh. Nếu trùng nhau vượt ngưỡng cấu hình, hệ thống tự xóa box nhỏ hơn (nhãn trùng lặp) và tự động tạo file backup nhãn cũ.

### 3. Lọc dữ liệu thông minh (AI Filtering with YOLO-World)
*   **Lọc ảnh đeo kính:** Sử dụng Zero-Shot YOLO-World tự động nhận diện người đeo kính cận (`eyeglasses`) hoặc kính râm (`sunglasses`) và tách riêng.
*   **Lọc ảnh mặt mộc (Rare Faces):** Sử dụng YOLO-World nhận diện và lọc ra những bức ảnh có khuôn mặt nguyên bản không đi kèm phụ kiện (không đeo kính, không đeo khẩu trang y tế, không đeo mặt nạ).

### 4. Huấn luyện & Xuất mô hình (Training & Compilation Prep)
*   **Chia Tập Dữ Liệu (Split Dataset):** Chia ngẫu nhiên tập dữ liệu gốc thành hai thư mục `train` và `val` theo tỷ lệ người dùng mong muốn (ví dụ: 80-20), tự động đồng bộ cả file ảnh và file nhãn.
*   **Tạo file NumPy Calibration (`.npy`):** Đọc các ảnh hiệu chuẩn, thực hiện resize letterbox chất lượng cao (giữ nguyên tỷ lệ ảnh, chèn nền xám `114`) phục vụ quá trình INT8 Quantization khi biên dịch mô hình trên chip AI Hailo.
*   **Xuất ONNX tối ưu cho Hailo:** Chuyển đổi mô hình PyTorch (`.pt`) sang định dạng `.onnx` tối ưu hóa riêng cho Hailo Compiler (sử dụng kích thước ảnh tĩnh, Float32, lược bỏ NMS và giản lược đồ thị).

### 5. Tiện ích hệ thống
*   **Tạo Shortcut Desktop:** Tạo một biểu tượng Shortcut trực tiếp ngoài màn hình Windows trỏ tới ứng dụng, hỗ trợ khởi động nhanh không cần thông qua dòng lệnh.

---

## 🛠️ Công nghệ sử dụng
- **Ngôn ngữ:** Python 3
- **GUI Engine:** Tkinter + Custom CSS-style Stylesheet (Dark Theme)
- **Xử lý đồ họa / Xem nhãn:** OpenCV (cv2), Pillow (PIL)
- **Mô hình AI:** Ultralytics YOLO & YOLO-World
- **Xử lý số liệu:** NumPy, PyTorch

---

## 📁 Cấu trúc thư mục nguồn
```text
Tools_dataset/
├── YoloDatasetToolkit.py    # Điểm khởi chạy chương trình (Main Entrypoint)
├── gui.py                   # Thiết kế giao diện và luồng xử lý GUI chính
├── Dockerfile               # File đóng gói container Docker
├── docker-compose.yml       # File cấu hình chạy nhanh Docker Compose
├── requirements.txt         # Danh sách thư viện Python cần dùng
├── README.md                # Hướng dẫn chung này
├── README_DOCKER.md         # Hướng dẫn triển khai Docker chi tiết
└── modules/                 # Chứa mã nguồn thuật toán xử lý của từng module
    ├── __init__.py          # Định nghĩa package python
    ├── auto_label.py
    ├── batch_rename.py
    ├── check_class_id.py
    ├── check_labels.py
    ├── clean_failed.py
    ├── clean_label_studio.py
    ├── create_npy.py
    ├── create_shortcut.py
    ├── export_onnx.py
    ├── extract_by_id.py
    ├── filter_glasses.py
    ├── filter_rare.py
    ├── multi_label.py
    ├── scan_overlap.py
    └── split_data.py
```

---

## 🚀 Hướng dẫn khởi chạy nhanh

### Cách 1: Chạy trực tiếp trên Windows (Cần Python)
1. Cài đặt Python 3 (tích chọn `Add Python to PATH`).
2. Cài đặt thư viện:
   ```bash
   pip install -r requirements.txt
   ```
3. Chạy ứng dụng:
   ```bash
   python YoloDatasetToolkit.py
   ```

### Cách 2: Chạy thông qua Docker (Không cần cài Python)
1. Đảm bảo đã mở Docker Desktop.
2. Chạy lệnh:
   ```bash
   docker-compose up --build
   ```
3. Truy cập trình duyệt web tại địa chỉ: **[http://localhost:8080](http://localhost:8080)** để sử dụng.
