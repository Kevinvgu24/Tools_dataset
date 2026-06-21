import os
import sys
import subprocess
import winreg
import tempfile

def get_desktop_path():
    """Retrieve the Windows Desktop path, handling OneDrive redirection and standard profiles."""
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders")
        path, _ = winreg.QueryValueEx(key, "Desktop")
        winreg.CloseKey(key)
        return os.path.expandvars(path)
    except Exception:
        # Fallback 1
        user_profile = os.environ.get("USERPROFILE")
        if user_profile:
            p1 = os.path.join(user_profile, "Desktop")
            if os.path.exists(p1):
                return p1
            p2 = os.path.join(user_profile, "OneDrive", "Desktop")
            if os.path.exists(p2):
                return p2
        # Fallback 2
        return os.path.join(os.path.expanduser("~"), "Desktop")

def run_create_shortcut(shortcut_name="YOLO Dataset Toolkit", dest_dir=None):
    """Create a Windows desktop shortcut pointing to pythonw.exe + YoloDatasetToolkit.py."""
    print("[TIẾN TRÌNH] Bắt đầu tạo shortcut cho ứng dụng...")
    
    try:
        # 1. Tìm thư mục chứa YoloDatasetToolkit.py
        modules_dir = os.path.dirname(os.path.abspath(__file__))
        toolkit_dir = os.path.dirname(modules_dir)
        target_script = os.path.join(toolkit_dir, "YoloDatasetToolkit.py")
        
        if not os.path.exists(target_script):
            print(f"[-] Lỗi: Không tìm thấy file chạy ứng dụng tại {target_script}")
            return False

        # 2. Xác định thư mục lưu shortcut
        if not dest_dir:
            dest_dir = get_desktop_path()
            
        if not os.path.exists(dest_dir):
            os.makedirs(dest_dir, exist_ok=True)
            
        shortcut_file = os.path.join(dest_dir, f"{shortcut_name}.lnk")
        
        # 3. Xác định python executable
        python_exe = sys.executable
        # Dùng pythonw.exe để chạy ứng dụng dạng GUI thuần, không hiện console phụ
        if python_exe.endswith("python.exe"):
            pythonw_exe = python_exe[:-10] + "pythonw.exe"
            if os.path.exists(pythonw_exe):
                python_exe = pythonw_exe

        print(f"[+] Thư mục Toolkit: {toolkit_dir}")
        print(f"[+] File target: {target_script}")
        print(f"[+] Python executable: {python_exe}")
        print(f"[+] Nơi lưu shortcut: {shortcut_file}")

        # 4. Sử dụng script PowerShell tạm thời (Ghi dạng UTF-8-sig để hỗ trợ tiếng Việt)
        ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_file}")
$Shortcut.TargetPath = "{python_exe}"
$Shortcut.Arguments = '"{target_script}"'
$Shortcut.WorkingDirectory = "{toolkit_dir}"
$Shortcut.Description = "YOLO Dataset & Labeling Toolkit (YoloDLT)"
$Shortcut.Save()
"""
        
        with tempfile.NamedTemporaryFile(suffix=".ps1", delete=False, mode="w", encoding="utf-8-sig") as temp_ps:
            temp_ps.write(ps_script)
            temp_ps_path = temp_ps.name

        # Chạy script PowerShell
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", temp_ps_path],
            capture_output=True,
            text=True
        )
        
        # Xóa file script tạm thời
        try:
            os.remove(temp_ps_path)
        except Exception:
            pass
        
        if result.returncode == 0 and os.path.exists(shortcut_file):
            print(f"[✅ THÀNH CÔNG] Đã tạo thành công shortcut '{shortcut_name}' tại Desktop!")
            print(f"[+] Đường dẫn shortcut: {shortcut_file}")
            return True
        else:
            print(f"[-] Lỗi khi tạo shortcut bằng PowerShell: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[-] Lỗi ngoại lệ khi tạo shortcut: {e}")
        return False
