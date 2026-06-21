import os
import glob
import shutil

def run_clean_failed(image_dir, label_dir, failed_dir):
    if not os.path.exists(image_dir) or not os.path.exists(label_dir):
        print("❌ Lỗi: Thư mục ảnh hoặc nhãn không tồn tại.")
        return

    failed_img_dir = os.path.join(failed_dir, "image")
    failed_lbl_dir = os.path.join(failed_dir, "label")
    os.makedirs(failed_img_dir, exist_ok=True)
    os.makedirs(failed_lbl_dir, exist_ok=True)

    image_paths = []
    for ext in ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.PNG'):
        image_paths.extend(glob.glob(os.path.join(image_dir, ext)))

    if not image_paths:
        print("❌ Không tìm thấy ảnh nào.")
        return

    print(f"Bắt đầu quét {len(image_paths)} ảnh...")
    moved_count = 0

    for img_path in image_paths:
        base_name = os.path.splitext(os.path.basename(img_path))[0]
        label_name = f"{base_name}.txt"
        label_path = os.path.join(label_dir, label_name)

        is_failed = False
        if not os.path.exists(label_path):
            is_failed = True
        elif os.path.getsize(label_path) == 0:
            is_failed = True
        else:
            with open(label_path, 'r') as f:
                content = f.read().strip()
                if not content:
                    is_failed = True

        if is_failed:
            if os.path.exists(img_path):
                shutil.move(img_path, os.path.join(failed_img_dir, os.path.basename(img_path)))
            if os.path.exists(label_path):
                shutil.move(label_path, os.path.join(failed_lbl_dir, label_name))
            moved_count += 1

    print("\n" + "="*50)
    print("✅ HOÀN TẤT DỌN DẸP!")
    print(f"[-] Đã giữ lại {len(image_paths) - moved_count} ảnh có nhãn đầy đủ.")
    print(f"[+] Đã di chuyển {moved_count} ảnh lỗi/không nhãn sang: {failed_dir}")
    print("="*50)
