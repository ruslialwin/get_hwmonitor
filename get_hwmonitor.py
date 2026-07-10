# import os
# import time
# import subprocess
# import mss
# import mss.tools
# import pygetwindow as gw

# # Lokasi file HWMonitor.exe
# HWMONITOR_PATH = r"C:\Program Files\CPUID\HWMonitor\HWMonitor.exe"

# # Folder penyimpanan screenshot
# output_folder = r"D:\\"

# waktu_sekarang = time.strftime("%Y-%m-%d_%H-%M-%S")
# nama_komputer = os.environ["COMPUTERNAME"]

# nama_file = os.path.join(
#     output_folder,
#     f"{nama_komputer}_hwmonitor_{waktu_sekarang}.png"
# )

# try:
#     # Cari apakah HWMonitor sudah berjalan
#     windows = gw.getWindowsWithTitle("CPUID HWMonitor")

#     # Jika belum ada, buka HWMonitor
#     if not windows:
#         print("HWMonitor belum berjalan, membuka aplikasi...")
#         subprocess.Popen(HWMONITOR_PATH)

#         # Tunggu hingga aplikasi muncul
#         for _ in range(15):
#             time.sleep(1)
#             windows = gw.getWindowsWithTitle("CPUID HWMonitor")
#             if windows:
#                 break

#     if windows:
#         hw_win = windows[0]

#         # Restore jika minimize
#         if hw_win.isMinimized:
#             hw_win.restore()

#         # Aktifkan jendela
#         hw_win.activate()

#         # Tunggu aplikasi selesai render
#         print("Menunggu HWMonitor loading...")
#         time.sleep(5)

#         # Tunggu ukuran jendela valid
#         for i in range(10):
#             width = hw_win.width
#             height = hw_win.height

#             if width > 100 and height > 100:
#                 break

#             print("Menunggu tampilan HWMonitor...")
#             time.sleep(1)

#         # Ambil koordinat jendela
#         left = hw_win.left
#         top = hw_win.top
#         width = hw_win.width
#         height = hw_win.height

#         # Screenshot menggunakan MSS
#         with mss.mss() as sct:
#             monitor = {
#                 "left": left,
#                 "top": top,
#                 "width": width,
#                 "height": height
#             }

#             img = sct.grab(monitor)
#             mss.tools.to_png(img.rgb, img.size, output=nama_file)

#         print(f"Berhasil menyimpan screenshot ke:\n{nama_file}")
#         hw_win.close()

#     else:
#         print("HWMonitor gagal dibuka.")

# except Exception as e:
#     print(f"Gagal mengambil screenshot: {e}")

import os
import time
import subprocess
import mss
import mss.tools
import pygetwindow as gw
import requests
import io

# Lokasi file HWMonitor.exe
HWMONITOR_PATH = r"C:\Program Files\CPUID\HWMonitor\HWMonitor.exe"

# Folder penyimpanan screenshot
output_folder = r"D:\\"

waktu_sekarang = time.strftime("%Y-%m-%d_%H-%M-%S")
nama_komputer = os.environ["COMPUTERNAME"]

nama_file = os.path.join(
    output_folder,
    f"{nama_komputer}_hwmonitor_{waktu_sekarang}.png"
)

try:
    # Cari apakah HWMonitor sudah berjalan
    windows = gw.getWindowsWithTitle("CPUID HWMonitor")

    # Jika belum ada, buka HWMonitor
    if not windows:
        print("HWMonitor belum berjalan, membuka aplikasi...")
        subprocess.Popen(HWMONITOR_PATH)

        # Tunggu hingga aplikasi muncul
        for _ in range(15):
            time.sleep(1)
            windows = gw.getWindowsWithTitle("CPUID HWMonitor")
            if windows:
                break

    if windows:
        hw_win = windows[0]

        # Restore jika minimize
        if hw_win.isMinimized:
            hw_win.restore()

        # Aktifkan jendela
        hw_win.activate()

        # Tunggu aplikasi selesai render
        print("Menunggu HWMonitor loading...")
        time.sleep(5)

        # Tunggu ukuran jendela valid
        for i in range(10):
            width = hw_win.width
            height = hw_win.height

            if width > 100 and height > 100:
                break

            print("Menunggu tampilan HWMonitor...")
            time.sleep(1)

        # Ambil koordinat jendela
        left = hw_win.left
        top = hw_win.top
        width = hw_win.width
        height = hw_win.height

        # Screenshot menggunakan MSS
        with mss.mss() as sct:
            monitor = {
                "left": left,
                "top": top,
                "width": width,
                "height": height
            }

            img = sct.grab(monitor)

        # Simpan ke memory (bytes)
        img_bytes = mss.tools.to_png(img.rgb, img.size)

        files = {
            "file": (
                f"{nama_komputer}_{waktu_sekarang}.png",
                io.BytesIO(img_bytes),
                "image/png"
            )
        }

        data = {
            "computer_name": nama_komputer,
            "capture_time": waktu_sekarang
        }

        response = requests.post(
            "https://api.domainanda.com/upload",
            files=files,
            data=data,
            timeout=30
        )

        if response.status_code == 200:
            print("Upload berhasil")
            print(response.text)
        else:
            print(f"Upload gagal: {response.status_code}")
            print(response.text)

except Exception as e:
    print(f"Gagal mengambil screenshot: {e}")