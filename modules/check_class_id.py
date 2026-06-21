import os
import glob
import shutil

def run_check_class_id(image_dir, label_dir, error_dir):
    if not os.path.exists(label_dir):
        print("❌ Lỗi: Thư mục nhãn không tồn tại.")
        return

    error_image_dir = os.path.join(error_dir, "image")
    error_label_dir = os.path.join(error_dir, "label")
    os.makedirs(error_image_dir, exist_ok=True)
    os.makedirs(error_label_dir, exist_ok=True)

    txt_files = glob.glob(os.path.join(label_dir, '*.txt'))
    if not txt_files:
        print("❌ Không tìm thấy file nhãn .txt nào.")
        return

    print(f"Bắt đầu kiểm tra {len(txt_files)} file nhãn...")
    error_count = 0

    for label_path in txt_files:
        has_error = False
        with open(label_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if parts and parts[0] != '0':
                    has_error = True
                    break

        if has_error:
            filename = os.path.basename(label_path)
            base_name = os.path.splitext(filename)[0]

            shutil.move(label_path, os.path.join(error_label_dir, filename))

            for ext in ['.jpg', '.jpeg', '.png', '.JPG', '.PNG']:
                img_path = os.path.join(image_dir, base_name + ext)
                if os.path.exists(img_path):
                    shutil.move(img_path, os.path.join(error_image_dir, os.path.basename(img_path)))
                    break
            error_count += 1

    print("\n" + "="*50)
    print("✅ HOÀN TẤT KIỂM TRA LỚP!")
    if error_count == 0:
        print("[+] Tuyệt vời! 100% dữ liệu có lớp nhãn là 0.")
    else:
        print(f"[-] Cảnh báo: Phát hiện {error_count} file chứa class ID khác 0.")
        print(f"[-] Đã di chuyển sang thư mục cách ly lỗi: {error_dir}")
    print("="*50)
