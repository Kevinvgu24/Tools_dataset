import os
import glob
from datetime import datetime

def run_auto_label(model_path, image_dir, label_dir, conf):
    if not model_path or not os.path.exists(model_path):
        print(f"❌ Lỗi: File model không tồn tại tại '{model_path}'")
        return
    if not image_dir or not os.path.exists(image_dir):
        print(f"❌ Lỗi: Thư mục ảnh không tồn tại tại '{image_dir}'")
        return

    os.makedirs(label_dir, exist_ok=True)

    print("Đang dọn dẹp các file nhãn cũ trong thư mục lưu...")
    old_labels = glob.glob(os.path.join(label_dir, '*.txt'))
    for old in old_labels:
        try:
            os.remove(old)
        except Exception as e:
            print(f"  Không thể xóa {old}: {e}")
    print(f"[-] Đã xóa {len(old_labels)} file nhãn cũ.")

    print("Đang tải thư viện Ultralytics YOLO (có thể mất vài giây)...")
    from ultralytics import YOLO
    model = YOLO(model_path)
    print("Mô hình đã tải xong.")

    image_paths = []
    for ext in ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.PNG'):
        image_paths.extend(glob.glob(os.path.join(image_dir, ext)))

    if not image_paths:
        print(f"❌ Không tìm thấy ảnh nào trong: {image_dir}")
        return

    print(f"Bắt đầu quét {len(image_paths)} ảnh với ngưỡng confidence={conf:.2f}...")
    success_count = 0
    failed_images = []

    for idx, img_path in enumerate(image_paths, 1):
        base_name = os.path.splitext(os.path.basename(img_path))[0]
        ext = os.path.splitext(img_path)[1]
        out_label_path = os.path.join(label_dir, f"{base_name}.txt")

        try:
            results = model.predict(source=img_path, conf=conf, verbose=False)
            result = results[0]

            if len(result.boxes) > 0:
                with open(out_label_path, 'w') as f:
                    boxes = result.boxes.xywhn
                    classes = result.boxes.cls
                    for i in range(len(boxes)):
                        class_id = int(classes[i].item())
                        x_center, y_center, width, height = boxes[i].tolist()
                        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
                success_count += 1
            else:
                # Tạo file nhãn trống
                open(out_label_path, 'w').close()
                failed_images.append(base_name + ext)
        except Exception as e:
            print(f"Lỗi ở ảnh {base_name}: {e}")

        if idx % 10 == 0 or idx == len(image_paths):
            print(f"Tiến trình: {idx}/{len(image_paths)} ảnh...")

    print("\n" + "="*50)
    print(f"✅ HOÀN TẤT! Đã gán nhãn thành công: {success_count}/{len(image_paths)} ảnh.")
    print("="*50)

    if failed_images:
        print(f"[CẢNH BÁO] Có {len(failed_images)} ảnh không phát hiện ra đối tượng.")
        log_path = os.path.join(os.path.dirname(label_dir), 'yolo_missing_faces_log.txt')
        with open(log_path, 'w', encoding='utf-8') as log_file:
            log_file.write("Danh sách ảnh không tìm thấy mặt (Confidence thấp):\n")
            log_file.write("===================================================\n")
            for name in failed_images:
                log_file.write(name + '\n')
        print(f"✅ Đã lưu danh sách lỗi vào: {log_path}")
