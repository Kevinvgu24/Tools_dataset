import os
import shutil

def run_extract_by_id(id_file_path, image_dir, label_dir, output_root):
    if not os.path.exists(id_file_path):
        print(f"❌ Lỗi: File danh sách ID không tồn tại tại '{id_file_path}'")
        return
    if not os.path.exists(image_dir) or not os.path.exists(label_dir):
        print("❌ Lỗi: Thư mục ảnh hoặc nhãn không tồn tại.")
        return

    out_img_dir = os.path.join(output_root, "images")
    out_lbl_dir = os.path.join(output_root, "labels")
    os.makedirs(out_img_dir, exist_ok=True)
    os.makedirs(out_lbl_dir, exist_ok=True)

    print("Đang đọc danh sách ID...")
    id_list = []
    try:
        with open(id_file_path, 'r') as f:
            for line in f:
                line_clean = line.strip()
                digits = ''.join(filter(str.isdigit, line_clean))
                if digits:
                    id_list.append(digits)
    except Exception as e:
        print(f"❌ Lỗi khi đọc file ID: {e}")
        return

    print(f"Tìm thấy {len(id_list)} mã ID. Bắt đầu sao chép...")
    success_count = 0

    for id_val in id_list:
        bases = [f"face_{id_val}", id_val, f"{int(id_val):05d}", f"face_{int(id_val):05d}"]
        
        found = False
        for base in set(bases):
            label_name = f"{base}.txt"
            src_label = os.path.join(label_dir, label_name)
            
            if os.path.exists(src_label):
                for ext in ['.jpg', '.jpeg', '.png', '.JPG', '.PNG']:
                    img_name = f"{base}{ext}"
                    src_img = os.path.join(image_dir, img_name)
                    
                    if os.path.exists(src_img):
                        shutil.copy2(src_img, os.path.join(out_img_dir, img_name))
                        shutil.copy2(src_label, os.path.join(out_lbl_dir, label_name))
                        success_count += 1
                        found = True
                        break
            if found:
                break
        
        if not found:
            print(f"⚠️ Không tìm thấy ảnh/nhãn cho ID: {id_val}")

    print("\n" + "="*50)
    print("✅ HOÀN TẤT TRÍCH XUẤT!")
    print(f"[+] Đã tách thành công {success_count} bộ ảnh và nhãn.")
    print(f"  - Thư mục ảnh: {out_img_dir}")
    print(f"  - Thư mục nhãn: {out_lbl_dir}")
    print("="*50)
