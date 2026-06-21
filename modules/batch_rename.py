import os
import glob
import uuid

def run_batch_rename(folder_path, prefix):
    if not os.path.exists(folder_path):
        print(f"❌ Lỗi: Thư mục không tồn tại: {folder_path}")
        return

    extensions = ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.PNG')
    image_files_set = set()
    for ext in extensions:
        image_files_set.update(glob.glob(os.path.join(folder_path, ext)))
        
    image_files = list(image_files_set)
    image_files.sort()

    if not image_files:
        print("❌ Không tìm thấy ảnh nào để đổi tên.")
        return

    print(f"Tìm thấy {len(image_files)} file ảnh. Đang đổi tên bước đệm (UUID)...")
    temp_files = []
    for old_path in image_files:
        filename = os.path.basename(old_path)
        if filename.startswith("temp_"):
            temp_files.append(old_path)
            continue
            
        ext = os.path.splitext(old_path)[1]
        temp_name = f"temp_{uuid.uuid4().hex}{ext}"
        temp_path = os.path.join(folder_path, temp_name)
        
        try:
            os.rename(old_path, temp_path)
            temp_files.append(temp_path)
        except Exception as e:
            print(f"Lỗi đổi tên đệm file {filename}: {e}")

    print("Đang đổi sang tên chính thức...")
    success_count = 0
    for index, temp_path in enumerate(temp_files, start=1):
        ext = os.path.splitext(temp_path)[1].lower()
        new_filename = f"{prefix}_{str(index).zfill(5)}{ext}"
        new_path = os.path.join(folder_path, new_filename)

        try:
            if os.path.exists(new_path) and temp_path != new_path:
                os.remove(new_path)
            os.rename(temp_path, new_path)
            success_count += 1
        except Exception as e:
            print(f"Không thể đổi tên sang {new_filename}: {e}")

    print(f"\n✅ Đã đổi tên thành công {success_count} file ảnh theo dạng '{prefix}_00001{ext}'")
