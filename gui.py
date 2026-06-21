import os
import sys
import threading
import queue
from datetime import datetime

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Bắt đầu chuyển hướng stdout/stderr sang Queue
class ConsoleRedirector:
    def __init__(self, log_queue):
        self.log_queue = log_queue

    def write(self, message):
        if message:
            self.log_queue.put(message)

    def flush(self):
        pass

class YoloDatasetToolkitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("YOLO Dataset & Labeling Toolkit (YoloDLT)")
        self.root.geometry("1100x750")
        self.root.minsize(950, 650)
        
        # Biến cấu hình toàn cục (được chia sẻ giữa các công cụ)
        self.config = {
            "workspace_dir": os.path.abspath(os.getcwd()),
            "model_path": "",
            "image_dir": "",
            "label_dir": "",
            "output_dir": "",
            "id_list_file": "",
            "yolo_conf": 0.40,
            "yolo_world_conf": 0.15,
            "overlap_iou": 0.60,
            "split_ratio": 0.20,
            "rename_prefix": "face",
            "multilabel_threshold": 1,
            "npy_target_size": 640,
            "onnx_imgsz": 640
        }
        
        # Queue để log thread-safe
        self.log_queue = queue.Queue()
        
        # Thiết lập chuyển hướng đầu ra
        self.redirector = ConsoleRedirector(self.log_queue)
        self.old_stdout = sys.stdout
        self.old_stderr = sys.stderr
        sys.stdout = self.redirector
        sys.stderr = self.redirector

        # Biến lưu trữ luồng đang chạy
        self.current_thread = None
        self.thread_running = False

        # Thiết lập giao diện màu tối (Dark Mode)
        self.setup_styles()
        self.create_layout()
        
        # Khởi động bộ quét hàng đợi log
        self.check_log_queue()
        
        # Chọn công cụ đầu tiên mặc định
        self.select_tool("auto_label")
        
        # Log khởi động
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Khởi tạo YOLO Dataset Toolkit thành công (Modular Mode).")
        print(f"[THƯ MỤC LÀM VIỆC] {self.config['workspace_dir']}")

    def __del__(self):
        # Khôi phục stdout/stderr khi đóng ứng dụng
        sys.stdout = self.old_stdout
        sys.stderr = self.old_stderr

    def setup_styles(self):
        self.bg_dark = "#1E1E1E"       # Nền chính
        self.bg_sidebar = "#252526"    # Nền sidebar
        self.bg_card = "#2D2D2D"       # Nền panel config
        self.bg_input = "#3C3C3C"      # Nền ô nhập liệu
        self.fg_light = "#CCCCCC"      # Chữ sáng
        self.fg_white = "#FFFFFF"      # Chữ trắng nổi bật
        self.accent_color = "#007ACC"  # Màu nhấn xanh VS Code
        self.accent_hover = "#1F97E5"  # Màu hover nhấn
        self.success_color = "#4CAF50" # Xanh lá
        self.error_color = "#F44336"   # Đỏ
        self.warning_color = "#FF9800" # Cam

        self.root.configure(bg=self.bg_dark)
        
        # Cấu hình Style của ttk
        style = ttk.Style()
        style.theme_use("clam")
        
        # Cấu hình Treeview (nếu dùng)
        style.configure("Treeview", background=self.bg_card, fieldbackground=self.bg_card, foreground=self.fg_light)
        
        # Cấu hình Scrollbar
        style.configure("Vertical.TScrollbar", background=self.bg_sidebar, troughcolor=self.bg_dark, bordercolor=self.bg_dark, arrowcolor=self.fg_light)
        
        # Cấu hình Progressbar
        style.configure("TProgressbar", thickness=10, troughcolor=self.bg_dark, background=self.accent_color)

    def create_layout(self):
        # Main container chia làm Sidebar và Workspace
        self.main_pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg=self.bg_dark, bd=0, sashwidth=4)
        self.main_pane.pack(fill=tk.BOTH, expand=True)

        # ----------------- SIDEBAR -----------------
        self.sidebar_frame = tk.Frame(self.main_pane, bg=self.bg_sidebar, width=240)
        self.sidebar_frame.pack_propagate(False)
        self.main_pane.add(self.sidebar_frame, minsize=220)

        # Tiêu đề Sidebar
        lbl_title = tk.Label(self.sidebar_frame, text="YOLO DATASET\nTOOLKIT", font=("Segoe UI", 14, "bold"), fg=self.accent_hover, bg=self.bg_sidebar, pady=15)
        lbl_title.pack(fill=tk.X)
        
        # Cuộn cho sidebar
        sidebar_canvas = tk.Canvas(self.sidebar_frame, bg=self.bg_sidebar, bd=0, highlightthickness=0)
        sidebar_scrollbar = ttk.Scrollbar(self.sidebar_frame, orient="vertical", command=sidebar_canvas.yview)
        self.sidebar_scroll_content = tk.Frame(sidebar_canvas, bg=self.bg_sidebar)

        self.sidebar_scroll_content.bind(
            "<Configure>",
            lambda e: sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))
        )

        sidebar_canvas.create_window((0, 0), window=self.sidebar_scroll_content, anchor="nw", width=220)
        sidebar_canvas.configure(yscrollcommand=sidebar_scrollbar.set)

        sidebar_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        sidebar_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Định nghĩa các nút công cụ trong sidebar
        self.tool_buttons = {}
        
        # Các nhóm công cụ
        groups = [
            ("GÁN NHÃN & CHECK NHÃN", [
                ("auto_label", "Auto Label (YOLO)"),
                ("check_labels", "Check & Draw Labels"),
                ("clean_failed", "Clean Failed Labels"),
                ("check_class_id", "Check Class ID"),
                ("multi_label", "Filter Multi-Label"),
                ("extract_by_id", "Extract Dataset by ID")
            ]),
            ("DỌN DẸP & ĐỔI TÊN", [
                ("batch_rename", "Batch Rename Images"),
                ("clean_label_studio", "Clean Label Studio"),
                ("scan_overlap", "Scan Overlap Boxes")
            ]),
            ("LỌC DỮ LIỆU THÔNG MINH", [
                ("filter_glasses", "Filter Glasses (YOLO)"),
                ("filter_rare", "Filter Rare Faces")
            ]),
            ("HUẤN LUYỆN & EXPORT", [
                ("split_data", "Split Train/Val"),
                ("create_npy", "Create Calibration NPY"),
                ("export_onnx", "Export Pt to ONNX")
            ]),
            ("HỆ THỐNG & TIỆN ÍCH", [
                ("create_shortcut", "Tạo Shortcut Desktop")
            ])
        ]

        for group_name, tools in groups:
            lbl_grp = tk.Label(self.sidebar_scroll_content, text=group_name, font=("Segoe UI", 9, "bold"), fg="#666666", bg=self.bg_sidebar, anchor="w", pady=6, padx=10)
            lbl_grp.pack(fill=tk.X)
            
            for tool_id, tool_name in tools:
                btn = tk.Button(
                    self.sidebar_scroll_content,
                    text=f"  {tool_name}",
                    font=("Segoe UI", 9),
                    fg=self.fg_light,
                    bg=self.bg_sidebar,
                    activebackground=self.bg_card,
                    activeforeground=self.fg_white,
                    bd=0,
                    anchor="w",
                    height=2,
                    cursor="hand2",
                    command=lambda tid=tool_id: self.select_tool(tid)
                )
                btn.pack(fill=tk.X, padx=5, pady=1)
                
                # Hiệu ứng hover
                btn.bind("<Enter>", lambda e, b=btn: self.on_btn_enter(b))
                btn.bind("<Leave>", lambda e, b=btn: self.on_btn_leave(b))
                
                self.tool_buttons[tool_id] = btn

        # ----------------- WORKSPACE -----------------
        self.workspace_frame = tk.Frame(self.main_pane, bg=self.bg_dark)
        self.main_pane.add(self.workspace_frame, minsize=600)

        # Tiêu đề công cụ hiện tại
        self.tool_title_frame = tk.Frame(self.workspace_frame, bg=self.bg_dark, pady=10, padx=20)
        self.tool_title_frame.pack(fill=tk.X)
        
        self.lbl_tool_title = tk.Label(self.tool_title_frame, text="Tên Công Cụ", font=("Segoe UI", 16, "bold"), fg=self.fg_white, bg=self.bg_dark, anchor="w")
        self.lbl_tool_title.pack(fill=tk.X)
        
        self.lbl_tool_desc = tk.Label(self.tool_title_frame, text="Mô tả công cụ sẽ xuất hiện tại đây...", font=("Segoe UI", 9, "italic"), fg=self.fg_light, bg=self.bg_dark, anchor="w", justify=tk.LEFT)
        self.lbl_tool_desc.pack(fill=tk.X, pady=2)

        # Khu vực chứa cấu hình cụ thể từng công cụ (Nội dung thay đổi)
        self.config_panel = tk.Frame(self.workspace_frame, bg=self.bg_card, bd=1, relief=tk.FLAT)
        self.config_panel.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # Khu vực điều khiển hành động & Thanh tiến trình
        self.control_frame = tk.Frame(self.workspace_frame, bg=self.bg_dark, padx=20, pady=5)
        self.control_frame.pack(fill=tk.X)
        
        self.progress_bar = ttk.Progressbar(self.control_frame, mode="indeterminate", style="TProgressbar")
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        self.btn_run = tk.Button(
            self.control_frame,
            text="CHẠY CÔNG CỤ",
            font=("Segoe UI", 11, "bold"),
            fg=self.fg_white,
            bg=self.accent_color,
            activebackground=self.accent_hover,
            activeforeground=self.fg_white,
            bd=0,
            height=2,
            cursor="hand2",
            command=self.run_current_tool
        )
        self.btn_run.pack(fill=tk.X, pady=5)

        # Khu vực Console Output
        self.console_frame = tk.Frame(self.workspace_frame, bg=self.bg_dark, padx=20, pady=10)
        self.console_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        lbl_console_title = tk.Label(self.console_frame, text="Báo Cáo & Logs Hệ Thống:", font=("Segoe UI", 10, "bold"), fg=self.fg_light, bg=self.bg_dark, anchor="w")
        lbl_console_title.pack(fill=tk.X, pady=2)

        # Text Console
        self.txt_console = tk.Text(self.console_frame, height=10, bg="#0C0C0C", fg="#FFFFFF", font=("Consolas", 10), bd=1, relief=tk.FLAT, state=tk.DISABLED)
        self.txt_console.pack(fill=tk.X, side=tk.LEFT, expand=True)
        
        console_scrollbar = ttk.Scrollbar(self.console_frame, orient="vertical", command=self.txt_console.yview)
        console_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_console.configure(yscrollcommand=console_scrollbar.set)
        
        # Tags màu cho console
        self.txt_console.tag_config("info", foreground="#CCCCCC")
        self.txt_console.tag_config("success", foreground="#81C784") # Green
        self.txt_console.tag_config("warning", foreground="#FFB74D") # Orange
        self.txt_console.tag_config("error", foreground="#E57373")   # Red
        self.txt_console.tag_config("accent", foreground="#64B5F6")  # Blue

    def on_btn_enter(self, btn):
        if btn["bg"] != self.bg_card:
            btn.configure(bg="#2D2D30", fg=self.fg_white)

    def on_btn_leave(self, btn):
        if btn["bg"] != self.bg_card:
            btn.configure(bg=self.bg_sidebar, fg=self.fg_light)

    def select_tool(self, tool_id):
        if self.thread_running:
            messagebox.showwarning("Cảnh báo", "Một công cụ đang chạy. Vui lòng đợi tiến trình hoàn thành.")
            return

        self.current_tool_id = tool_id
        
        # Cập nhật trạng thái các nút ở sidebar
        for tid, btn in self.tool_buttons.items():
            if tid == tool_id:
                btn.configure(bg=self.bg_card, fg=self.accent_hover, font=("Segoe UI", 9, "bold"))
            else:
                btn.configure(bg=self.bg_sidebar, fg=self.fg_light, font=("Segoe UI", 9))

        # Xóa panel cũ
        for widget in self.config_panel.winfo_children():
            widget.destroy()

        # Render form cấu hình tương ứng
        if tool_id == "auto_label":
            self.setup_auto_label_ui()
        elif tool_id == "check_labels":
            self.setup_check_labels_ui()
        elif tool_id == "clean_failed":
            self.setup_clean_failed_ui()
        elif tool_id == "check_class_id":
            self.setup_check_class_id_ui()
        elif tool_id == "multi_label":
            self.setup_multi_label_ui()
        elif tool_id == "extract_by_id":
            self.setup_extract_by_id_ui()
        elif tool_id == "batch_rename":
            self.setup_batch_rename_ui()
        elif tool_id == "clean_label_studio":
            self.setup_clean_label_studio_ui()
        elif tool_id == "scan_overlap":
            self.setup_scan_overlap_ui()
        elif tool_id == "filter_glasses":
            self.setup_filter_glasses_ui()
        elif tool_id == "filter_rare":
            self.setup_filter_rare_ui()
        elif tool_id == "split_data":
            self.setup_split_data_ui()
        elif tool_id == "create_npy":
            self.setup_create_npy_ui()
        elif tool_id == "export_onnx":
            self.setup_export_onnx_ui()
        elif tool_id == "create_shortcut":
            self.setup_create_shortcut_ui()

    # ----------------- PATH PICKER HELPERS -----------------
    def add_path_picker(self, parent, label_text, config_key, is_folder=True, row=0):
        lbl = tk.Label(parent, text=label_text, font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl.grid(row=row, column=0, padx=15, pady=8, sticky="w")
        
        entry_var = tk.StringVar(value=self.config[config_key])
        
        entry = tk.Entry(parent, textvariable=entry_var, font=("Segoe UI", 10), fg=self.fg_white, bg=self.bg_input, insertbackground=self.fg_white, bd=1, relief=tk.FLAT, width=50)
        entry.grid(row=row, column=1, padx=5, pady=8, sticky="ew")
        
        def browse():
            if is_folder:
                path = filedialog.askdirectory(title=f"Chọn {label_text}")
            else:
                filetypes = [("Tất cả các file", "*.*")]
                if "model" in config_key:
                    filetypes = [("YOLO PyTorch Model", "*.pt")]
                elif "file" in config_key or "log" in config_key:
                    filetypes = [("Text File", "*.txt"), ("Log File", "*.log")]
                path = filedialog.askopenfilename(title=f"Chọn {label_text}", filetypes=filetypes)
            
            if path:
                path = os.path.abspath(path)
                entry_var.set(path)
                self.config[config_key] = path

        btn = tk.Button(parent, text="Duyệt...", font=("Segoe UI", 9), fg=self.fg_white, bg="#4E4E50", activebackground="#606063", activeforeground=self.fg_white, bd=0, padx=12, cursor="hand2", command=browse)
        btn.grid(row=row, column=2, padx=15, pady=8)

        # Lưu lại var để cập nhật sau
        entry.bind("<FocusOut>", lambda e: self.update_config_from_entry(config_key, entry_var.get()))
        return entry_var

    def update_config_from_entry(self, config_key, val):
        self.config[config_key] = val

    # ----------------- DETAILED UI SETUPS FOR EACH TOOL -----------------

    def setup_auto_label_ui(self):
        self.lbl_tool_title.configure(text="Auto Labeling (YOLO)")
        self.lbl_tool_desc.configure(text="Chạy mô hình YOLO pre-trained (.pt) quét thư mục ảnh tự động để tạo các nhãn tọa độ YOLO (.txt).")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["model_path"]:
            self.config["model_path"] = os.path.join(self.config["workspace_dir"], "yolo11s.pt")
        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "val")
        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "val")

        self.add_path_picker(p, "File Model (.pt):", "model_path", is_folder=False, row=0)
        self.add_path_picker(p, "Thư mục Ảnh gốc:", "image_dir", is_folder=True, row=1)
        self.add_path_picker(p, "Thư mục Lưu Nhãn:", "label_dir", is_folder=True, row=2)

        # Threshold slider
        lbl_conf = tk.Label(p, text="Độ tin cậy (Confidence):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_conf.grid(row=3, column=0, padx=15, pady=15, sticky="w")
        
        conf_var = tk.DoubleVar(value=self.config["yolo_conf"])
        lbl_conf_val = tk.Label(p, text=f"{self.config['yolo_conf']:.2f}", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_conf_val.grid(row=3, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = float(val)
            lbl_conf_val.configure(text=f"{v:.2f}")
            self.config["yolo_conf"] = v

        slider = ttk.Scale(p, from_=0.05, to=0.95, variable=conf_var, command=on_slider)
        slider.grid(row=3, column=1, padx=5, pady=15, sticky="ew")

    def setup_check_labels_ui(self):
        self.lbl_tool_title.configure(text="Check & Draw Labels (OpenCV)")
        self.lbl_tool_desc.configure(text="Trình xem nhãn đồ họa OpenCV. Vẽ các bounding box lên ảnh.\nNhấn 'D': Ảnh tiếp theo | 'A': Ảnh trước | 'C': Sao chép ảnh+nhãn lọc sang thư mục khác | 'Q': Thoát xem.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "train")
        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "train")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "filtered")

        self.add_path_picker(p, "Thư mục Ảnh:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "Thư mục Nhãn:", "label_dir", is_folder=True, row=1)
        self.add_path_picker(p, "Thư mục Lưu Lọc (Nút C):", "output_dir", is_folder=True, row=2)

    def setup_clean_failed_ui(self):
        self.lbl_tool_title.configure(text="Dọn Ảnh Lỗi Auto-Label")
        self.lbl_tool_desc.configure(text="Quét tập dữ liệu để tìm những ảnh không có nhãn hoặc có file nhãn trống (size = 0) và di chuyển chúng sang thư mục lỗi để xử lý lại.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "val")
        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "val")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "failed_manual")

        self.add_path_picker(p, "Thư mục Ảnh val:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "Thư mục Nhãn val:", "label_dir", is_folder=True, row=1)
        self.add_path_picker(p, "Thư mục Cách Ly Lỗi:", "output_dir", is_folder=True, row=2)

    def setup_check_class_id_ui(self):
        self.lbl_tool_title.configure(text="Kiểm Tra Class ID (Lọc Lớp Khác 0)")
        self.lbl_tool_desc.configure(text="Kiểm tra xem nhãn có chứa ID lớp nào khác 0 không (trong YOLO 1 lớp duy nhất là 0). Nếu phát hiện lỗi sẽ di chuyển bộ ảnh+nhãn lỗi ra riêng.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "val")
        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "val")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "error_class")

        self.add_path_picker(p, "Thư mục Ảnh:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "Thư mục Nhãn:", "label_dir", is_folder=True, row=1)
        self.add_path_picker(p, "Thư mục Lưu Lỗi:", "output_dir", is_folder=True, row=2)

    def setup_multi_label_ui(self):
        self.lbl_tool_title.configure(text="Lọc Ảnh Có Nhiều Nhãn (Multi-Label Filter)")
        self.lbl_tool_desc.configure(text="Lọc và copy các bộ ảnh+nhãn có số lượng bounding box lớn hơn ngưỡng đặt trước (phù hợp lọc ảnh có > 1 khuôn mặt trong chân dung).")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "train")
        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "train")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "fix_multi")

        self.add_path_picker(p, "Thư mục Ảnh gốc:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "Thư mục Nhãn gốc:", "label_dir", is_folder=True, row=1)
        self.add_path_picker(p, "Thư mục Output lưu:", "output_dir", is_folder=True, row=2)

        # Threshold slider
        lbl_thresh = tk.Label(p, text="Ngưỡng Số Box Tối Đa (Threshold):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_thresh.grid(row=3, column=0, padx=15, pady=15, sticky="w")
        
        thresh_var = tk.IntVar(value=self.config["multilabel_threshold"])
        lbl_thresh_val = tk.Label(p, text=f"{self.config['multilabel_threshold']}", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_thresh_val.grid(row=3, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = int(float(val))
            lbl_thresh_val.configure(text=f"{v}")
            self.config["multilabel_threshold"] = v

        slider = ttk.Scale(p, from_=1, to=10, variable=thresh_var, command=on_slider)
        slider.grid(row=3, column=1, padx=5, pady=15, sticky="ew")

    def setup_extract_by_id_ui(self):
        self.lbl_tool_title.configure(text="Trích xuất bộ dữ liệu theo ID log")
        self.lbl_tool_desc.configure(text="Đọc danh sách mã số ID từ file txt (ví dụ: missing_faces_log.txt), tìm các file ảnh và nhãn face_<ID> tương ứng để di chuyển vào thư mục riêng.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["id_list_file"]:
            self.config["id_list_file"] = os.path.join(self.config["workspace_dir"], "missing_faces_log.txt")
        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "val")
        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "val")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "extracted_by_id")

        self.add_path_picker(p, "File danh sách ID (.txt):", "id_list_file", is_folder=False, row=0)
        self.add_path_picker(p, "Thư mục Ảnh:", "image_dir", is_folder=True, row=1)
        self.add_path_picker(p, "Thư mục Nhãn:", "label_dir", is_folder=True, row=2)
        self.add_path_picker(p, "Thư mục Đích Lưu:", "output_dir", is_folder=True, row=3)

    def setup_batch_rename_ui(self):
        self.lbl_tool_title.configure(text="Đổi Tên Ảnh Hàng Loạt (Batch Rename)")
        self.lbl_tool_desc.configure(text="Đổi tên tất cả ảnh trong thư mục chỉ định thành định dạng đồng bộ: face_00001.jpg, face_00002.png...\n(Chương trình đổi qua UUID đệm tránh lỗi trùng đè cực kỳ an toàn).")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "train")

        self.add_path_picker(p, "Thư mục Ảnh cần đổi tên:", "image_dir", is_folder=True, row=0)
        
        # Tiền tố tên
        lbl_prefix = tk.Label(p, text="Tiền tố tên (Prefix):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_prefix.grid(row=1, column=0, padx=15, pady=8, sticky="w")
        
        pref_var = tk.StringVar(value=self.config["rename_prefix"])
        entry_pref = tk.Entry(p, textvariable=pref_var, font=("Segoe UI", 10), fg=self.fg_white, bg=self.bg_input, insertbackground=self.fg_white, bd=1, relief=tk.FLAT, width=30)
        entry_pref.grid(row=1, column=1, padx=5, pady=8, sticky="w")
        entry_pref.bind("<FocusOut>", lambda e: self.update_config_from_entry("rename_prefix", pref_var.get()))

    def setup_clean_label_studio_ui(self):
        self.lbl_tool_title.configure(text="Đổi Tên Nhãn Label Studio (Clean Filename)")
        self.lbl_tool_desc.configure(text="Label Studio xuất nhãn đi kèm chuỗi mã hash ngẫu nhiên phía trước tên file (VD: a12bc-face_00001.txt).\nCông cụ này giúp xóa mã thừa và đưa về tên chuẩn (face_00001.txt).")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "train")

        self.add_path_picker(p, "Thư mục chứa file Nhãn (.txt):", "label_dir", is_folder=True, row=0)

    def setup_scan_overlap_ui(self):
        self.lbl_tool_title.configure(text="Quét & Xóa Box Trùng Nhau (Overlap Scanner)")
        self.lbl_tool_desc.configure(text="Quét các file nhãn để phát hiện các bounding box đè lên nhau quá nhiều (IoU lớn).\nTự động xóa khung nhỏ hơn bị trùng lặp và backup file nhãn cũ để phòng hờ.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["label_dir"]:
            self.config["label_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "labels", "train")

        self.add_path_picker(p, "Thư mục chứa nhãn (.txt):", "label_dir", is_folder=True, row=0)

        # Slider overlap ratio
        lbl_iou = tk.Label(p, text="Ngưỡng đè nhau (IoU Threshold):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_iou.grid(row=1, column=0, padx=15, pady=15, sticky="w")
        
        iou_var = tk.DoubleVar(value=self.config["overlap_iou"])
        lbl_iou_val = tk.Label(p, text=f"{self.config['overlap_iou']:.2f}", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_iou_val.grid(row=1, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = float(val)
            lbl_iou_val.configure(text=f"{v:.2f}")
            self.config["overlap_iou"] = v

        slider = ttk.Scale(p, from_=0.10, to=0.90, variable=iou_var, command=on_slider)
        slider.grid(row=1, column=1, padx=5, pady=15, sticky="ew")

    def setup_filter_glasses_ui(self):
        self.lbl_tool_title.configure(text="Lọc Ảnh Có Kính (YOLO-World)")
        self.lbl_tool_desc.configure(text="Sử dụng Zero-Shot YOLO-World tự động phát hiện 'eyeglasses' (kính cận) và 'sunglasses' (kính râm).\nChỉ copy các ảnh phát hiện ra có đeo kính sang thư mục đích.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "train")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "has_glasses")

        self.add_path_picker(p, "Thư mục Ảnh gốc cần lọc:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "Thư mục lưu Ảnh có kính:", "output_dir", is_folder=True, row=1)

        # Slider threshold
        lbl_conf = tk.Label(p, text="Độ tin cậy lọc (Confidence):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_conf.grid(row=2, column=0, padx=15, pady=15, sticky="w")
        
        conf_var = tk.DoubleVar(value=self.config["yolo_world_conf"])
        lbl_conf_val = tk.Label(p, text=f"{self.config['yolo_world_conf']:.2f}", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_conf_val.grid(row=2, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = float(val)
            lbl_conf_val.configure(text=f"{v:.2f}")
            self.config["yolo_world_conf"] = v

        slider = ttk.Scale(p, from_=0.05, to=0.80, variable=conf_var, command=on_slider)
        slider.grid(row=2, column=1, padx=5, pady=15, sticky="ew")

    def setup_filter_rare_ui(self):
        self.lbl_tool_title.configure(text="Lọc Ảnh 'Mặt Mộc' (YOLO-World)")
        self.lbl_tool_desc.configure(text="Sử dụng YOLO-World lọc ra các bức ảnh chỉ có khuôn mặt nguyên bản ('human face').\nSẽ bỏ qua (không copy) các ảnh phát hiện thấy có kính, khẩu trang y tế, mặt nạ, v.v.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "images", "train")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "datasets", "rare_faces")

        self.add_path_picker(p, "Thư mục Ảnh gốc quét:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "Thư mục Đích lưu mặt mộc:", "output_dir", is_folder=True, row=1)

    def setup_split_data_ui(self):
        self.lbl_tool_title.configure(text="Chia Dataset Train/Val (Split Dataset)")
        self.lbl_tool_desc.configure(text="Tự động chia ngẫu nhiên dataset trong thư mục chỉ định.\nSẽ di chuyển tỷ lệ phần trăm ảnh và file nhãn .txt tương ứng từ thư mục train sang thư mục val.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["workspace_dir"]:
            self.config["workspace_dir"] = os.path.abspath(os.getcwd())

        self.add_path_picker(p, "Thư mục chứa Dataset (gồm images/labels):", "workspace_dir", is_folder=True, row=0)

        # Ratio slider
        lbl_ratio = tk.Label(p, text="Tỷ lệ chia thư mục Val:", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_ratio.grid(row=1, column=0, padx=15, pady=15, sticky="w")
        
        ratio_var = tk.DoubleVar(value=self.config["split_ratio"])
        lbl_ratio_val = tk.Label(p, text=f"{self.config['split_ratio']*100:.0f}%", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_ratio_val.grid(row=1, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = float(val)
            lbl_ratio_val.configure(text=f"{v*100:.0f}%")
            self.config["split_ratio"] = v

        slider = ttk.Scale(p, from_=0.05, to=0.50, variable=ratio_var, command=on_slider)
        slider.grid(row=1, column=1, padx=5, pady=15, sticky="ew")

    def setup_create_npy_ui(self):
        self.lbl_tool_title.configure(text="Tạo File NumPy Calibration (.npy)")
        self.lbl_tool_desc.configure(text="Đọc thư mục ảnh hiệu chuẩn, thực hiện resize chất lượng cao (letterbox - giữ tỷ lệ, nền xám 114) bằng Pillow,\nsau đó xuất ra một file .npy duy nhất dùng cho INT8 quantization (Compiler Hailo).")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["image_dir"]:
            self.config["image_dir"] = os.path.join(self.config["workspace_dir"], "calib")
        if not self.config["output_dir"]:
            self.config["output_dir"] = os.path.join(self.config["workspace_dir"], "calibration_dataset_pil.npy")

        self.add_path_picker(p, "Thư mục Ảnh hiệu chuẩn:", "image_dir", is_folder=True, row=0)
        self.add_path_picker(p, "File .npy đầu ra:", "output_dir", is_folder=False, row=1)

        # Target size
        lbl_size = tk.Label(p, text="Kích thước ảnh YOLO (Target Size):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_size.grid(row=2, column=0, padx=15, pady=15, sticky="w")
        
        size_var = tk.IntVar(value=self.config["npy_target_size"])
        lbl_size_val = tk.Label(p, text=f"{self.config['npy_target_size']}", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_size_val.grid(row=2, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = int(float(val))
            lbl_size_val.configure(text=f"{v}")
            self.config["npy_target_size"] = v

        slider = ttk.Scale(p, from_=320, to=1280, variable=size_var, command=on_slider)
        slider.grid(row=2, column=1, padx=5, pady=15, sticky="ew")

    def setup_export_onnx_ui(self):
        self.lbl_tool_title.configure(text="Export YOLO PyTorch (.pt) sang ONNX")
        self.lbl_tool_desc.configure(text="Export model YOLO đã train sang định dạng ONNX tối ưu cho compiler Hailo:\nkích thước tĩnh, export Float32, đơn giản hóa đồ thị (simplify), không chứa NMS.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if not self.config["model_path"]:
            self.config["model_path"] = os.path.join(self.config["workspace_dir"], "yolo26m.pt")

        self.add_path_picker(p, "Chọn file model PyTorch (.pt):", "model_path", is_folder=False, row=0)

        # Size slider
        lbl_size = tk.Label(p, text="Kích thước input ảnh (imgsz):", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_size.grid(row=1, column=0, padx=15, pady=15, sticky="w")
        
        size_var = tk.IntVar(value=self.config["onnx_imgsz"])
        lbl_size_val = tk.Label(p, text=f"{self.config['onnx_imgsz']}", font=("Segoe UI", 10, "bold"), fg=self.fg_white, bg=self.bg_card, width=5)
        lbl_size_val.grid(row=1, column=2, padx=15, pady=15)
        
        def on_slider(val):
            v = int(float(val))
            lbl_size_val.configure(text=f"{v}")
            self.config["onnx_imgsz"] = v

        slider = ttk.Scale(p, from_=320, to=1280, variable=size_var, command=on_slider)
        slider.grid(row=1, column=1, padx=5, pady=15, sticky="ew")

    def setup_create_shortcut_ui(self):
        self.lbl_tool_title.configure(text="Tạo Shortcut Desktop")
        self.lbl_tool_desc.configure(text="Tạo lối tắt (Shortcut) trên Desktop Windows giúp bạn click và mở nhanh ứng dụng này từ màn hình chính.")
        
        p = tk.Frame(self.config_panel, bg=self.bg_card)
        p.pack(fill=tk.BOTH, expand=True, pady=10)
        p.columnconfigure(1, weight=1)

        if "shortcut_name" not in self.config:
            self.config["shortcut_name"] = "YOLO Dataset Toolkit"
        if "shortcut_dir" not in self.config:
            from .modules.create_shortcut import get_desktop_path
            self.config["shortcut_dir"] = get_desktop_path()

        # Nhập tên Shortcut
        lbl_name = tk.Label(p, text="Tên Shortcut:", font=("Segoe UI", 10), fg=self.fg_light, bg=self.bg_card, anchor="w")
        lbl_name.grid(row=0, column=0, padx=15, pady=8, sticky="w")
        
        name_var = tk.StringVar(value=self.config["shortcut_name"])
        entry_name = tk.Entry(p, textvariable=name_var, font=("Segoe UI", 10), fg=self.fg_white, bg=self.bg_input, insertbackground=self.fg_white, bd=1, relief=tk.FLAT, width=30)
        entry_name.grid(row=0, column=1, padx=5, pady=8, sticky="w")
        entry_name.bind("<FocusOut>", lambda e: self.update_config_from_entry("shortcut_name", name_var.get()))

        # Chọn đường dẫn lưu Shortcut
        self.add_path_picker(p, "Thư mục lưu Shortcut:", "shortcut_dir", is_folder=True, row=1)

    # ----------------- REAL-TIME LOG MONITORING -----------------
    def check_log_queue(self):
        """Đọc tin nhắn từ log_queue và in lên Text console widget."""
        while not self.log_queue.empty():
            try:
                msg = self.log_queue.get_nowait()
                self.write_to_console(msg)
            except queue.Empty:
                break
        self.root.after(50, self.check_log_queue)

    def write_to_console(self, text):
        self.txt_console.configure(state=tk.NORMAL)
        
        # Phân tích dòng chữ để tô màu
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if not line.strip() and i == len(lines)-1:
                continue
                
            display_line = line
            if i < len(lines)-1 or len(lines) > 1:
                display_line += "\n"
                
            tag = "info"
            lower_line = line.lower()
            
            if "success" in lower_line or "thành công" in lower_line or "✅" in line or "[+]" in line or "đạt chuẩn" in lower_line or "hoàn tất" in lower_line:
                tag = "success"
            elif "error" in lower_line or "lỗi" in lower_line or "❌" in line or "[-] lỗi" in lower_line or "critical" in lower_line:
                tag = "error"
            elif "warning" in lower_line or "cảnh báo" in lower_line or "warning:" in lower_line:
                tag = "warning"
            elif "bắt đầu" in lower_line or "đang" in lower_line or "tiến trình" in lower_line:
                tag = "accent"
                
            # Xử lý ký tự \r của tqdm
            if "\r" in line:
                parts = line.split("\r")
                display_line = parts[-1] + ("\n" if (i < len(lines)-1 or len(lines) > 1) else "")
            
            self.txt_console.insert(tk.END, display_line, tag)
            self.txt_console.see(tk.END)
            
        self.txt_console.configure(state=tk.DISABLED)

    def clear_console(self):
        self.txt_console.configure(state=tk.NORMAL)
        self.txt_console.delete("1.0", tk.END)
        self.txt_console.configure(state=tk.DISABLED)

    # ----------------- BACKGROUND THREADING LOGIC -----------------
    def run_current_tool(self):
        if self.thread_running:
            return

        self.clear_console()
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Khởi động tác vụ: {self.lbl_tool_title.cget('text')}...")
        
        self.progress_bar.start(10)
        self.btn_run.configure(state=tk.DISABLED, text="ĐANG CHẠY...", bg="#555555")
        self.thread_running = True
        
        self.current_thread = threading.Thread(target=self.worker_thread_wrapper)
        self.current_thread.daemon = True
        self.current_thread.start()

    def worker_thread_wrapper(self):
        try:
            # Chọn hàm xử lý tương ứng từ các module tách biệt
            if self.current_tool_id == "auto_label":
                from .modules import run_auto_label
                run_auto_label(
                    self.config["model_path"],
                    self.config["image_dir"],
                    self.config["label_dir"],
                    self.config["yolo_conf"]
                )
            elif self.current_tool_id == "check_labels":
                from .modules import run_check_labels
                run_check_labels(
                    self.config["image_dir"],
                    self.config["label_dir"],
                    self.config["output_dir"]
                )
            elif self.current_tool_id == "clean_failed":
                from .modules import run_clean_failed
                run_clean_failed(
                    self.config["image_dir"],
                    self.config["label_dir"],
                    self.config["output_dir"]
                )
            elif self.current_tool_id == "check_class_id":
                from .modules import run_check_class_id
                run_check_class_id(
                    self.config["image_dir"],
                    self.config["label_dir"],
                    self.config["output_dir"]
                )
            elif self.current_tool_id == "multi_label":
                from .modules import run_multi_label
                run_multi_label(
                    self.config["image_dir"],
                    self.config["label_dir"],
                    self.config["output_dir"],
                    self.config["multilabel_threshold"]
                )
            elif self.current_tool_id == "extract_by_id":
                from .modules import run_extract_by_id
                run_extract_by_id(
                    self.config["id_list_file"],
                    self.config["image_dir"],
                    self.config["label_dir"],
                    self.config["output_dir"]
                )
            elif self.current_tool_id == "batch_rename":
                from .modules import run_batch_rename
                run_batch_rename(
                    self.config["image_dir"],
                    self.config["rename_prefix"]
                )
            elif self.current_tool_id == "clean_label_studio":
                from .modules import run_clean_label_studio
                run_clean_label_studio(
                    self.config["label_dir"]
                )
            elif self.current_tool_id == "scan_overlap":
                from .modules import run_scan_overlap
                run_scan_overlap(
                    self.config["label_dir"],
                    self.config["overlap_iou"]
                )
            elif self.current_tool_id == "filter_glasses":
                from .modules import run_filter_glasses
                run_filter_glasses(
                    self.config["image_dir"],
                    self.config["output_dir"],
                    self.config["yolo_world_conf"]
                )
            elif self.current_tool_id == "filter_rare":
                from .modules import run_filter_rare
                run_filter_rare(
                    self.config["image_dir"],
                    self.config["output_dir"]
                )
            elif self.current_tool_id == "split_data":
                from .modules import run_split_data
                run_split_data(
                    self.config["workspace_dir"],
                    self.config["split_ratio"]
                )
            elif self.current_tool_id == "create_npy":
                from .modules import run_create_npy
                run_create_npy(
                    self.config["image_dir"],
                    self.config["output_dir"],
                    self.config["npy_target_size"]
                )
            elif self.current_tool_id == "export_onnx":
                from .modules import run_export_onnx
                run_export_onnx(
                    self.config["model_path"],
                    self.config["onnx_imgsz"]
                )
            elif self.current_tool_id == "create_shortcut":
                from .modules import run_create_shortcut
                run_create_shortcut(
                    self.config["shortcut_name"],
                    self.config["shortcut_dir"]
                )
                
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Tác vụ hoàn tất thành công.")
        except Exception as e:
            print(f"\n❌ LỖI NGHIÊM TRỌNG TRONG TIẾN TRÌNH: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.root.after(0, self.on_task_finished)

    def on_task_finished(self):
        self.progress_bar.stop()
        self.btn_run.configure(state=tk.NORMAL, text="CHẠY CÔNG CỤ", bg=self.accent_color)
        self.thread_running = False
