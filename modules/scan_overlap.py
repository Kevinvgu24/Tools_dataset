import os
import shutil

def run_scan_overlap(labels_folder, threshold):
    if not os.path.exists(labels_folder):
        print(f"❌ Lỗi: Thư mục không tồn tại: {labels_folder}")
        return

    def get_coords(xc, yc, w, h):
        return xc - w/2, yc - h/2, xc + w/2, yc + h/2

    def check_overlap(box1, box2):
        w1, h1 = box1[3], box1[4]
        w2, h2 = box2[3], box2[4]
        x1_min, y1_min, x1_max, y1_max = get_coords(box1[1], box1[2], w1, h1)
        x2_min, y2_min, x2_max, y2_max = get_coords(box2[1], box2[2], w2, h2)
        
        inter_x_min = max(x1_min, x2_min)
        inter_y_min = max(y1_min, y2_min)
        inter_x_max = min(x1_max, x2_max)
        inter_y_max = min(y1_max, y2_max)

        if inter_x_min < inter_x_max and inter_y_min < inter_y_max:
            inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
            area1 = w1 * h1
            area2 = w2 * h2
            min_area = min(area1, area2)
            if min_area == 0:
                return False, None
            
            overlap_ratio = inter_area / min_area
            if overlap_ratio > threshold:
                return True, (1 if area1 < area2 else 2)
        return False, None

    parent_dir = os.path.dirname(labels_folder)
    backup_folder = os.path.join(parent_dir, "backup_labels_overlap_cleanup")
    os.makedirs(backup_folder, exist_ok=True)

    print(f"Quét đè box trong: {labels_folder}")
    print(f"Các file bị thay đổi sẽ được backup trước tại: {backup_folder}")

    fixed_count = 0
    txt_files = [f for f in os.listdir(labels_folder) if f.endswith('.txt')]

    for filename in txt_files:
        filepath = os.path.join(labels_folder, filename)
        with open(filepath, 'r') as file:
            lines = file.readlines()

        if len(lines) < 2:
            continue

        boxes = []
        original_lines = []
        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 5:
                boxes.append([int(parts[0])] + [float(x) for x in parts[1:5]])
                original_lines.append(line)

        to_remove = set()
        for i in range(len(boxes)):
            for j in range(i+1, len(boxes)):
                is_overlap, smaller = check_overlap(boxes[i], boxes[j])
                if is_overlap:
                    to_remove.add(i if smaller == 1 else j)

        if to_remove:
            shutil.copy2(filepath, os.path.join(backup_folder, filename))
            
            lines_keep = [original_lines[i] for i in range(len(original_lines)) if i not in to_remove]
            with open(filepath, 'w') as file:
                file.writelines(lines_keep)
            print(f"✅ Đã dọn dẹp {filename} (Xóa {len(to_remove)} box nhỏ trùng lặp)")
            fixed_count += 1

    print(f"\n✅ Hoàn tất quét! Tự động sửa xong {fixed_count} file nhãn.")
