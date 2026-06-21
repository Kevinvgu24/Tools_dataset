import os
import random
import shutil

def run_split_data(base_dir, val_ratio):
    img_train_dir = os.path.join(base_dir, "images", "train")
    lbl_train_dir = os.path.join(base_dir, "labels", "train")
    img_val_dir = os.path.join(base_dir, "images", "val")
    lbl_val_dir = os.path.join(base_dir, "labels", "val")

    if not os.path.exists(img_train_dir):
        print(f"❌ Lỗi: Thư mục train ảnh không tồn tại: {img_train_dir}")
        return

    os.makedirs(img_val_dir, exist_ok=True)
    os.makedirs(lbl_val_dir, exist_ok=True)

    all_images = [f for f in os.listdir(img_train_dir) if f.endswith(('.jpg', '.jpeg', '.png', '.JPG', '.PNG'))]
    if not all_images:
        print("❌ Không tìm thấy ảnh nào trong thư mục train.")
        return

    random.shuffle(all_images)
    val_count = int(len(all_images) * val_ratio)
    val_images = all_images[:val_count]

    print(f"Bắt đầu chuyển ngẫu nhiên {val_count} bộ dữ liệu sang thư mục 'val'...")
    for name in val_images:
        lbl_name = os.path.splitext(name)[0] + ".txt"
        
        try:
            shutil.move(os.path.join(img_train_dir, name), os.path.join(img_val_dir, name))
        except Exception as e:
            print(f"Lỗi di chuyển ảnh {name}: {e}")
            
        lbl_path = os.path.join(lbl_train_dir, lbl_name)
        if os.path.exists(lbl_path):
            try:
                shutil.move(lbl_path, os.path.join(lbl_val_dir, lbl_name))
            except Exception as e:
                print(f"Lỗi di chuyển nhãn {lbl_name}: {e}")

    print(f"\n✅ Đã chia xong dataset! Đã chuyển {val_count} ảnh/nhãn sang 'val'.")
