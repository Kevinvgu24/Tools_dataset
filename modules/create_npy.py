import os
import glob
import numpy as np
from PIL import Image

def run_create_npy(input_dir, output_file, target_size):
    if not os.path.exists(input_dir):
        print(f"❌ Lỗi: Thư mục ảnh calibration không tồn tại: {input_dir}")
        return

    image_paths = glob.glob(os.path.join(input_dir, '*.[jp][pn]g')) + glob.glob(os.path.join(input_dir, '*.[JP][PN]G'))
    if not image_paths:
        print("❌ Không tìm thấy file ảnh jpg/png nào.")
        return

    print(f"Bắt đầu xử lý {len(image_paths)} ảnh...")
    image_list = []

    def letterbox_image(image, size):
        orig_w, orig_h = image.size
        scale = min(size / orig_w, size / orig_h)
        new_w = int(orig_w * scale)
        new_h = int(orig_h * scale)
        resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        new_img = Image.new("RGB", (size, size), (114, 114, 114))
        paste_x = (size - new_w) // 2
        paste_y = (size - new_h) // 2
        new_img.paste(resized, (paste_x, paste_y))
        return new_img

    for path in image_paths:
        try:
            img = Image.open(path).convert("RGB")
            processed = letterbox_image(img, target_size)
            img_array = np.array(processed, dtype=np.uint8)
            image_list.append(img_array)
        except Exception as e:
            print(f"  ⚠️ Lỗi xử lý {os.path.basename(path)}: {e}")

    if not image_list:
        print("❌ Không có ảnh nào được xử lý thành công.")
        return

    final_numpy = np.array(image_list, dtype=np.uint8)
    np.save(output_file, final_numpy)

    print("\n" + "="*50)
    print(f"✅ HOÀN TẤT TẠO FILE CALIB NPY!")
    print(f"[+] File lưu tại: {os.path.abspath(output_file)}")
    print(f"[+] Kích thước tensor: {final_numpy.shape}")
    print("="*50)
