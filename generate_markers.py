# generate_markers.py
import cv2
import cv2.aruco as aruco
import os

# 1. Cấu hình
OUTPUT_DIR = "markers_print" # Thư mục chứa ảnh
DICT_TYPE = aruco.DICT_4X4_50 # Phải GIỐNG HỆT trong config.py
IDS_TO_PRINT = [1, 2, 5]      # Các ID cần dùng (như trong config.py)
PIXEL_SIZE = 500              # Độ phân giải ảnh (500x500 px)

# 2. Tạo thư mục nếu chưa có
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 3. Load từ điển Aruco
aruco_dict = aruco.getPredefinedDictionary(DICT_TYPE)

print(f"--- ĐANG TẠO MÃ ARUCO ({len(IDS_TO_PRINT)} cái) ---")

for marker_id in IDS_TO_PRINT:
    # Sinh ra ảnh (Ma trận đen trắng)
    img = aruco.generateImageMarker(aruco_dict, marker_id, PIXEL_SIZE)
    
    # Lưu xuống ổ cứng
    filename = f"{OUTPUT_DIR}/marker_id_{marker_id}.png"
    cv2.imwrite(filename, img)
    print(f"✅ Đã tạo: {filename}")

print("\nĐÃ XONG! Hãy vào thư mục 'markers_print' để lấy ảnh.")
print("LƯU Ý: Khi in ra giấy, hãy đo cạnh hình vuông đen xem có đúng 10cm (0.1m) không nhé!")