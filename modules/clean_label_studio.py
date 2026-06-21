import os
import glob

def run_clean_label_studio(label_dir):
    if not os.path.exists(label_dir):
        print(f"❌ Lỗi: Thư mục không tồn tại: {label_dir}")
        return

    txt_files = glob.glob(os.path.join(label_dir, '*.txt'))
    if not txt_files:
        print("❌ Không tìm thấy file nhãn .txt nào.")
        return

    print(f"Tìm thấy {len(txt_files)} file. Tiến hành xóa mã hash dư thừa...")
    renamed_count = 0
    skipped_count = 0

    for file_path in txt_files:
        filename = os.path.basename(file_path)
        if '-' in filename:
            new_filename = filename.split('-', 1)[1]
            new_file_path = os.path.join(label_dir, new_filename)
            try:
                if os.path.exists(new_file_path):
                    os.remove(new_file_path)
                os.rename(file_path, new_file_path)
                renamed_count += 1
            except Exception as e:
                print(f"Lỗi đổi tên {filename}: {e}")
        else:
            skipped_count += 1

    print("\n" + "="*50)
    print("✅ HOÀN TẤT DỌN TÊN FILE!")
    print(f"[+] Đã đổi tên sạch hash thành công: {renamed_count} file.")
    print(f"[-] Bỏ qua (không có hash): {skipped_count} file.")
    print("="*50)
