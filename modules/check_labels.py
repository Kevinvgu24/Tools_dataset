import os
import glob
import shutil
import cv2

def run_check_labels(image_dir, label_dir, output_dir):
    if not os.path.exists(image_dir):
        print(f"❌ Thư mục ảnh không tồn tại: {image_dir}")
        return
    if not os.path.exists(label_dir):
        print(f"❌ Thư mục nhãn không tồn tại: {label_dir}")
        return

    os.makedirs(output_dir, exist_ok=True)
    filter_img_dir = os.path.join(output_dir, "images")
    filter_lbl_dir = os.path.join(output_dir, "labels")
    os.makedirs(filter_img_dir, exist_ok=True)
    os.makedirs(filter_lbl_dir, exist_ok=True)

    image_paths = []
    for ext in ('*.jpg', '*.jpeg', '*.png', '*.JPG', '*.PNG'):
        image_paths.extend(glob.glob(os.path.join(image_dir, ext)))

    if not image_paths:
        print(f"❌ Không tìm thấy ảnh nào tại {image_dir}")
        return

    image_paths.sort()
    total_images = len(image_paths)

    print("Đang khởi tạo trình xem OpenCV...")
    print("VUI LÒNG TẬP TRUNG VÀO CỬA SỔ ẢNH MỚI MỞ VÀ SỬ DỤNG PHÍM:")
    print("  - Phím 'D': Tiến tới ảnh tiếp theo")
    print("  - Phím 'A': Lùi lại ảnh trước đó")
    print("  - Phím 'C': LỌC (Copy ảnh+nhãn hiện tại sang thư mục lọc và tự động tiến tới)")
    print("  - Phím 'Q' hoặc ESC: Đóng trình xem")

    window_name = "YOLO Dataset Visual Checker"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    index = 0
    while index < total_images:
        img_path = image_paths[index]
        img = cv2.imread(img_path)

        if img is not None:
            img_h, img_w = img.shape[:2]
            base_name = os.path.splitext(os.path.basename(img_path))[0]
            label_path = os.path.join(label_dir, f"{base_name}.txt")

            # Vẽ nhãn
            if os.path.exists(label_path) and os.path.getsize(label_path) > 0:
                with open(label_path, 'r') as f:
                    for line in f:
                        parts = line.strip().split()
                        if len(parts) == 5:
                            _, x_center, y_center, norm_w, norm_h = map(float, parts)
                            w_pix = int(norm_w * img_w)
                            h_pix = int(norm_h * img_h)
                            x_min = int((x_center * img_w) - (w_pix / 2))
                            y_min = int((y_center * img_h) - (h_pix / 2))
                            cv2.rectangle(img, (x_min, y_min), (x_min + w_pix, y_min + h_pix), (0, 255, 0), 2)
            else:
                cv2.putText(img, "NO LABEL / FACE DETECTED", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

            # Vẽ text trạng thái
            status_text = f"{index + 1}/{total_images} | {base_name}.jpg"
            cv2.putText(img, status_text, (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

            # Resize cho vừa màn hình nếu to quá
            if img_h > 700:
                scale = 700.0 / img_h
                img = cv2.resize(img, (int(img_w * scale), int(img_h * scale)))

            cv2.imshow(window_name, img)

        key = cv2.waitKey(0) & 0xFF

        if key == ord('d') or key == 83: # 'd' hoặc Phím mũi tên phải
            index += 1
            if index >= total_images:
                print("Đã đến ảnh cuối cùng.")
                index = total_images - 1
        elif key == ord('a') or key == 81: # 'a' hoặc Phím mũi tên trái
            index -= 1
            if index < 0:
                print("Đây là bức ảnh đầu tiên.")
                index = 0
        elif key == ord('c'):
            # Copy ảnh và nhãn
            dest_img = os.path.join(filter_img_dir, os.path.basename(img_path))
            shutil.copy2(img_path, dest_img)
            
            if os.path.exists(label_path):
                dest_lbl = os.path.join(filter_lbl_dir, f"{base_name}.txt")
                shutil.copy2(label_path, dest_lbl)
            print(f"✅ Đã lọc: {base_name} (Đã copy vào {output_dir})")
            
            index += 1
            if index >= total_images:
                index = total_images - 1
        elif key == ord('q') or key == 27: # 'q' hoặc ESC
            break

    cv2.destroyAllWindows()
    print("Đã đóng trình xem nhãn OpenCV.")
