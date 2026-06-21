import os
import sys
import tkinter as tk

# Đảm bảo python tìm thấy package Tools_dataset khi chạy trực tiếp hoặc gián tiếp
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from Tools_dataset.gui import YoloDatasetToolkitApp

if __name__ == "__main__":
    root = tk.Tk()
    app = YoloDatasetToolkitApp(root)
    root.mainloop()
