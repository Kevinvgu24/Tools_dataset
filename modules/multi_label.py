import os
import shutil

def run_multi_label(image_dir, label_dir, output_root, threshold):
    if not os.path.exists(image_dir) or not os.path.exists(label_dir):
        print("❌ Lỗi: Thư mục ảnh hoặc nhãn gốc không tồn tại.")
        return

    out_img_dir = os.path.join(output_root, "images")
    out_lbl_dir = os.path.join(output_root, "labels")
    os.makedirs(out_img_dir, exist_ok=True)
    os.makedirs(out_lbl_dir, exist_ok=True)

    txt_files = [f for f in os.listdir(label_dir) if f.endswith('.txt')]
    print(f"Đang quét {len(txt_files)} file nhãn với ngưỡng > {threshold} đối tượng...")
    error_count = 0

    for file_name in txt_files:
        label_path = os.path.join(label_dir, file_name)
        try:
            with open(label_path, 'r') as f:
                lines = f.readlines()

            if len(lines) > threshold:
                error_count += 1
                base_name = os.path.splitext(file_name)[0]

                shutil.copy2(label_path, os.path.join(out_lbl_dir, file_name))

                for ext in ['.jpg', '.png', '.jpeg', '.JPG', '.PNG']:
                    img_name = base_name + ext
                    img_path = os.path.join(image_dir, img_name)
                    if os.path.exists(img_path):
                        shutil.copy2(img_path, os.path.join(out_img_dir, img_name))
                        break
        except Exception as e:
            print(f"Lỗi khi đọc file {file_name}: {e}")

    print("\n" + "="*50)
    print("✅ HOÀN TẤT LỌC MULTI-LABEL!")
    print(f"[-] Đã tìm thấy và tách {error_count} ảnh có nhiều nhãn.")
    print(f"[+] Dữ liệu tách được lưu tại: {output_root}")
    print("="*50)
