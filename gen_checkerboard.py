import cv2
import numpy as np

# --- CẤU HÌNH ---
# Số giao điểm bên trong (Inner Corners) mà code calibrate yêu cầu
# Bạn đang dùng (9, 6) trong file calibrate.py
INNER_CORNERS_WIDTH = 9
INNER_CORNERS_HEIGHT = 6

# Để có N giao điểm, ta cần N+1 ô vuông
SQUARES_WIDTH = INNER_CORNERS_WIDTH + 1   # 10 ô ngang
SQUARES_HEIGHT = INNER_CORNERS_HEIGHT + 1 # 7 ô dọc

# Kích thước 1 ô vuông tính bằng Pixel (Độ phân giải để in)
# 200px là đủ nét cho khổ giấy A4
SQUARE_PIXEL_SIZE = 200 

# Tạo một lề trắng xung quanh (Margin) để camera dễ nhận diện
MARGIN_PIXEL = 100 

# --- XỬ LÝ ---
# Tính kích thước ảnh tổng thể
img_width = (SQUARES_WIDTH * SQUARE_PIXEL_SIZE) + (2 * MARGIN_PIXEL)
img_height = (SQUARES_HEIGHT * SQUARE_PIXEL_SIZE) + (2 * MARGIN_PIXEL)

# Tạo nền trắng (255)
image = np.ones((img_height, img_width), dtype=np.uint8) * 255

print(f"Đang tạo bàn cờ: {SQUARES_WIDTH}x{SQUARES_HEIGHT} ô vuông...")

for r in range(SQUARES_HEIGHT):
    for c in range(SQUARES_WIDTH):
        # Logic bàn cờ: Nếu tổng hàng + cột là số lẻ thì tô đen
        if (r + c) % 2 == 1:
            # Tính tọa độ góc trên bên trái của ô vuông
            x1 = MARGIN_PIXEL + (c * SQUARE_PIXEL_SIZE)
            y1 = MARGIN_PIXEL + (r * SQUARE_PIXEL_SIZE)
            
            # Tính tọa độ góc dưới bên phải
            x2 = x1 + SQUARE_PIXEL_SIZE
            y2 = y1 + SQUARE_PIXEL_SIZE
            
            # Vẽ hình chữ nhật màu đen (0)
            cv2.rectangle(image, (x1, y1), (x2, y2), 0, -1)

# --- LƯU ẢNH ---
filename = "checkerboard_print_me.png"
cv2.imwrite(filename, image)

print(f"✅ ĐÃ XONG! File ảnh được lưu tại: {filename}")
print("--- HƯỚNG DẪN IN ---")
print("1. Mở file ảnh lên và nhấn Print.")
print("2. Trong cài đặt máy in, chọn 'Scale: 100%' hoặc 'Actual Size' (Đừng chọn Fit to Page).")
print("3. Sau khi in, dùng thước kẻ đo cạnh 1 ô vuông đen bất kỳ.")
print("4. Nhập số đo được (đổi ra mét) vào biến SQUARE_SIZE trong file calibrate.py")