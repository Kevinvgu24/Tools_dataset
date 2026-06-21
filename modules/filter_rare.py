import os
import shutil

def run_filter_rare(input_dir, output_dir):
    if not os.path.exists(input_dir):
        print(f"❌ Lỗi: Thư mục nguồn không tồn tại: {input_dir}")
        return

    os.makedirs(output_dir, exist_ok=True)

    print("Đang tải mô hình YOLO-World...")
    from ultralytics import YOLOWorld
    model = YOLOWorld('yolov8s-world.pt')
    
    target = "human face"
    accessories = ["glasses", "sunglasses", "medical mask", "face mask"]
    model.set_classes([target] + accessories)
    print("Mô hình đã tải xong.")

    image_files = [f for f in os.listdir(input_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    print(f"Bắt đầu quét {len(image_files)} ảnh tìm 'mặt mộc'...")
    count = 0

    for idx, filename in enumerate(image_files, 1):
        img_path = os.path.join(input_dir, filename)
        try:
            results = model.predict(img_path, device=0, verbose=False)
            detected = []
            for r in results:
                for c in r.boxes.cls:
                    detected.append(model.names[int(c)])

            has_face = target in detected
            has_accessory = any(acc in detected for acc in accessories)

            if has_face and not has_accessory:
                shutil.copy2(img_path, os.path.join(output_dir, filename))
                count += 1
                print(f"  [+] ĐẠT CHUẨN (Mặt mộc): {filename}")
        except Exception as e:
            print(f"Lỗi ảnh {filename}: {e}")

        if idx % 20 == 0 or idx == len(image_files):
            print(f"Tiến trình quét: {idx}/{len(image_files)}...")

    print(f"\n✅ Hoàn tất! Đã lọc được {count}/{len(image_files)} ảnh chỉ có mặt mộc sang: {output_dir}")
