import os
import shutil

def run_filter_glasses(input_folder, output_folder, conf):
    if not os.path.exists(input_folder):
        print(f"❌ Lỗi: Thư mục ảnh nguồn không tồn tại: {input_folder}")
        return

    os.makedirs(output_folder, exist_ok=True)

    print("Đang tải mô hình YOLO-World (yolov8s-world.pt)...")
    from ultralytics import YOLO
    model = YOLO('yolov8s-world.pt')
    model.set_classes(["eyeglasses", "sunglasses"])
    print("Mô hình đã tải xong.")

    image_files = [f for f in os.listdir(input_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    print(f"Bắt đầu quét {len(image_files)} ảnh...")
    count = 0

    for idx, filename in enumerate(image_files, 1):
        filepath = os.path.join(input_folder, filename)
        try:
            results = model.predict(filepath, conf=conf, verbose=False)
            if len(results[0].boxes) > 0:
                shutil.copy2(filepath, os.path.join(output_folder, filename))
                count += 1
                print(f"  [+] Phát hiện đeo kính: {filename}")
        except Exception as e:
            print(f"Lỗi ảnh {filename}: {e}")

        if idx % 20 == 0 or idx == len(image_files):
            print(f"Tiến trình quét: {idx}/{len(image_files)}...")

    print(f"\n✅ Hoàn tất lọc kính! Đã sao chép {count} ảnh có kính sang: {output_folder}")
