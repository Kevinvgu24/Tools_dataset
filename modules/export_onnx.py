import os

def run_export_onnx(model_path, imgsz):
    if not os.path.exists(model_path):
        print(f"❌ Lỗi: File model PyTorch không tồn tại: {model_path}")
        return

    print("Đang tải thư viện YOLO...")
    from ultralytics import YOLO
    model = YOLO(model_path)
    print(f"Model đã tải. Bắt đầu export sang ONNX với imgsz={imgsz}...")

    export_path = model.export(
        format="onnx",
        imgsz=imgsz,
        half=False,
        dynamic=False,
        simplify=True,
        opset=11,
        nms=False
    )

    print("\n" + "="*50)
    print(f"✅ EXPORT ONNX THÀNH CÔNG!")
    print(f"[+] Đường dẫn file xuất: {export_path}")
    print("="*50)
