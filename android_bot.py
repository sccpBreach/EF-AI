import subprocess
import time
import cv2
import numpy as np
import re
from typing import Tuple, Optional

class AndroidController:
    """
    Professional Android Controller using ADB.
    Optimized for low-latency screen capture and input injection.
    """
    
    def __init__(self, device_id: Optional[str] = None):
        self.device_id = device_id
        self.resolution = self.get_screen_resolution()
        print(f"✅ Connected to Android Device: {device_id or 'Default'}")
        print(f"📱 Screen Resolution: {self.resolution}")

    def _run_adb(self, command: str, return_output: bool = False) -> Optional[str]:
        """Menjalankan perintah ADB dengan error handling."""
        prefix = f"adb -s {self.device_id}" if self.device_id else "adb"
        full_command = f"{prefix} {command}"
        
        try:
            result = subprocess.run(
                full_command, 
                shell=True, 
                capture_output=return_output, 
                text=True if return_output else False,
                timeout=5
            )
            if result.returncode != 0 and return_output:
                # print(f"⚠️ ADB Warning: {result.stderr.decode()}")
                pass
            return result.stdout.decode() if return_output else None
        except Exception as e:
            print(f"❌ ADB Error: {e}")
            return None

    def get_screen_resolution(self) -> Tuple[int, int]:
        """Mendapatkan resolusi layar HP."""
        output = self._run_adb("shell wm size", return_output=True)
        if output:
            match = re.search(r"(\d+)x(\d+)", output)
            if match:
                return int(match.group(1)), int(match.group(2))
        return 1920, 1080 # Default fallback

    def capture_screen(self) -> Optional[np.ndarray]:
        """
        Mengambil screenshot dari HP dan mengubahnya menjadi array OpenCV.
        Menggunakan metode pipe untuk kecepatan maksimal.
        """
        try:
            # Perintah: adb exec-out screencap -p
            # -p output format PNG langsung ke stdout
            cmd = f"adb -s {self.device_id} exec-out screencap -p" if self.device_id else "adb exec-out screencap -p"
            
            process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE)
            img_bytes = process.communicate()[0]
            
            if not img_bytes:
                return None
                
            img_array = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
                
            # Konversi BGR ke RGB jika diperlukan untuk vision engine
            # OpenCV default BGR, tapi kebanyakan model vision butuh RGB
            # Kita biarkan BGR untuk konsistensi dengan OpenCV template matching
            return img
            
        except Exception as e:
            print(f"❌ Capture Error: {e}")
            return None

    def tap(self, x: int, y: int):
        """Melakukan tap pada koordinat x, y."""
        # Skalakan koordinat jika resolusi berbeda (opsional, disini assume 1:1)
        self._run_adb(f"shell input tap {x} {y}")

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: int = 300):
        """Melakukan swipe dari (x1,y1) ke (x2,y2) dengan durasi ms."""
        self._run_adb(f"shell input swipe {x1} {y1} {x2} {y2} {duration}")

    def key_event(self, code: int):
        """Mengirim event kunci (misal: Back=4, Home=3)."""
        self._run_adb(f"shell input keyevent {code}")

    def text_input(self, text: str):
        """Memasukkan teks."""
        # Escape karakter khusus
        safe_text = text.replace(" ", "%s").replace("'", "'\\''")
        self._run_adb(f"shell input text '{safe_text}'")

    def start_app(self, package_name: str):
        """Membuka aplikasi FC Mobile."""
        # Command untuk memulai activity utama
        self._run_adb(f"shell monkey -p {package_name} -c android.intent.category.LAUNCHER 1")

    def stop_app(self, package_name: str):
        """Menutup aplikasi paksa."""
        self._run_adb(f"shell am force-stop {package_name}")

# --- Contoh Penggunaan Bot FC Mobile di Android ---

def run_android_bot():
    # 1. Inisialisasi Controller
    # Ganti 'EMULATOR' dengan serial number dari 'adb devices' jika pakai emulator
    # Kosongkan jika hanya 1 device terhubung
    controller = AndroidController(device_id=None) 
    
    # Paket nama FC Mobile (bisa berbeda tergantung region/update)
    # Biasanya: com.ea.gp.fifamobile
    PACKAGE_NAME = "com.ea.gp.fifamobile"
    
    print("\n🚀 Memulai Bot FC Mobile Android...")
    
    # 2. Buka Game
    print("📂 Membuka aplikasi FC Mobile...")
    controller.start_app(PACKAGE_NAME)
    time.sleep(5) # Tunggu loading
    
    # 3. Loop Utama (Game Loop)
    print("👁️  Memulai deteksi layar...")
    
    iteration = 0
    while iteration < 10: # Coba 10 iterasi untuk demo
        start_time = time.time()
        
        # Ambil layar
        screen = controller.capture_screen()
        
        if screen is not None:
            h, w, _ = screen.shape
            print(f"🖼️  Frame diterima: {w}x{h} | FPS Est: {1/(time.time()-start_time):.2f}")
            
            # --- LOGIKA VISI DI SINI ---
            # Contoh: Deteksi tombol "Next Match" di tengah bawah
            # center_x, center_y = w // 2, h - 100
            
            # Simulasi logika sederhana:
            # Jika di menu, tap tengah. Jika di game, jangan sentuh (atau lakukan aksi)
            
            if iteration == 0:
                print("👆 Menekan tombol 'Start' di tengah layar (Simulasi)")
                controller.tap(w // 2, h // 2)
            
            iteration += 1
        else:
            print("❌ Gagal mengambil screenshot. Cek koneksi USB/ADB.")
            time.sleep(1)
            
        # Jaga agar tidak terlalu cepat (human delay simulation)
        time.sleep(0.5)

    print("✅ Selesai demonstrasi.")

if __name__ == "__main__":
    # Pastikan HP terhubung via USB dan USB Debugging nyala
    try:
        run_android_bot()
    except KeyboardInterrupt:
        print("\n🛑 Bot dihentikan oleh user.")
