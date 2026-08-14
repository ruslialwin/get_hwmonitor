import os
import time
import subprocess
import mss
import mss.tools
import pygetwindow as gw
import requests
import io
import logging

# ==================== CONFIG LOGGING ====================
logging.basicConfig(
    filename="agent_error.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
# ========================================================

HWMONITOR_PATH = r"C:\Program Files\CPUID\HWMonitor\HWMonitor.exe"
waktu_sekarang = time.strftime("%Y-%m-%d_%H-%M-%S")
nama_komputer = os.environ.get("COMPUTERNAME", "UNKNOWN_PC")

def wait_for_window(keyword, timeout=60):
    """Mencari jendela berdasarkan keyword hingga batas timeout"""
    start = time.time()
    while time.time() - start < timeout:
        windows = [
            w for w in gw.getAllWindows()
            if keyword.lower() in w.title.lower()
        ]
        if windows:
            return windows[0]
        time.sleep(1)
    return None

try:
    logging.info("Script dimulai.")
    
    # 1. Cek apakah HWMonitor sudah terbuka, jika belum jalankan aplikasinya
    hw_win = wait_for_window("HWMonitor", timeout=5)
    
    if not hw_win:
        print("HWMonitor belum berjalan, membuka aplikasi...")
        logging.info("HWMonitor tidak ditemukan. Mencoba membuka aplikasi...")
        subprocess.Popen(HWMONITOR_PATH)
        
        print("Menunggu HWMonitor terbuka...")
        hw_win = wait_for_window("HWMonitor", timeout=60) # Tunggu maksimal 60 detik

    # 2. Jika tetap tidak ditemukan setelah dibuka, lempar error
    if not hw_win:
        raise TimeoutError("HWMonitor tidak kunjung terbuka setelah batas waktu.")

    print("HWMonitor ditemukan dan terbuka!")
    
    # 3. Handle status jendela (Minimize / Focus)
    if hw_win.isMinimized:
        hw_win.restore()

    try:
        hw_win.activate()
    except Exception as e:
        logging.warning(f"Gagal aktivasi jendela via .activate(), dicoba via restore: {e}")
        hw_win.minimize()
        hw_win.restore()

    print("Menunggu HWMonitor loading data...")
    time.sleep(15)  # Beri waktu HWMonitor membaca sensor hardware

    # 4. Validasi ukuran jendela agar tidak 0x0
    for i in range(10):
        if hw_win.width > 100 and hw_win.height > 100:
            break
        print("Menunggu tampilan HWMonitor siap...")
        time.sleep(1)

    left, top, width, height = hw_win.left, hw_win.top, hw_win.width, hw_win.height
    logging.info(f"Koordinat ditemukan - L:{left}, T:{top}, W:{width}, H:{height}")

    if width <= 0 or height <= 0:
        raise ValueError(f"Ukuran jendela tidak valid: {width}x{height}")

    # 5. Ambil Screenshot
    print("Mengambil screenshot...")
    with mss.MSS() as sct:
        monitor = {"left": left, "top": top, "width": width, "height": height}
        img = sct.grab(monitor)

    img_bytes = mss.tools.to_png(img.rgb, img.size)

    # 6. Siapkan data & upload ke server
    files = {
        "image": (f"{nama_komputer}_{waktu_sekarang}.png", io.BytesIO(img_bytes), "image/png")
    }
    data = {
        "device_id": nama_komputer,
        "hostname": nama_komputer,
        "source": "HWMonitor",
    }

    print("Mengirim data ke server...")
    response = requests.post(
        "https://datek.my.id/api/agent/screenshots",
        headers={"Authorization": "Bearer datek-agent-007"},
        files=files,
        data=data,
        timeout=30
    )

    if response.status_code in [200, 201]:
        print(f"Upload berhasil: {response.status_code}")
        logging.info(f"Upload sukses. Response: {response.text}")
    else:
        print(f"Upload gagal: {response.status_code}")
        logging.error(f"Server menolak upload. Status: {response.status_code}, Response: {response.text}")
    
    # 7. Tutup jendela HWMonitor setelah selesai
    hw_win.close()

except Exception as e:
    logging.exception("Terjadi error fatal pada sistem:")
    print(f"\n[ERROR FATAL]: {e}")

print("\nProses selesai.")
input("Tekan Enter untuk keluar...")