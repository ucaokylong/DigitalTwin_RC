# config.py
# ==============================================================================
# TỆP CẤU HÌNH HỆ THỐNG DIGITAL TWIN RC CAR
# ==============================================================================

import numpy as np

# --- 1. CẤU HÌNH HỆ THỐNG (SYSTEM MODE) ---
# "SIM": Chạy trên Laptop, dùng phím giả lập, Camera Laptop.
# "REAL": Chạy trên Raspberry Pi, dùng Arduino, Camera Pi.
RUN_MODE = "SIM" 

# Tần số cập nhật vòng lặp (Delta Time)
# 0.05s = 20Hz (Đủ mượt cho web và không quá tải mạng)
DT = 0.05 

# --- 2. CẤU HÌNH MẠNG (NETWORK - SOCKET.IO) ---
# Nếu chạy SIM trên cùng máy: Dùng '127.0.0.1' (Localhost)
# Nếu chạy REAL: Điền IP của Laptop vào đây (Ví dụ: '192.168.1.10')
SERVER_IP = '127.0.0.1' 
SERVER_PORT = 5000

# --- 3. THÔNG SỐ VẬT LÝ ROBOT (PHYSICS) ---
# Dùng cho thuật toán Dead Reckoning (Dự đoán vị trí khi mù)
WHEEL_BASE = 0.25   # Khoảng cách giữa trục trước và sau (Đơn vị: Mét)
MAX_SPEED = 1.0     # Tốc độ tối đa giả định (m/s)
MAX_STEER = 0.6     # Góc lái tối đa (Radian) ~ 34 độ

# --- 4. CẤU HÌNH CAMERA & ARUCO (VISION) ---
# Loại từ điển mã sử dụng (4x4 gọn nhẹ, dễ bắt nét)
ARUCO_DICT_TYPE = "DICT_4X4_50"

# Kích thước in thực tế của mã (QUAN TRỌNG ĐỂ TÍNH Z)
# Hãy đo cạnh của hình vuông đen in trên giấy. Ví dụ: 10cm = 0.1m
MARKER_SIZE = 0.1 

# Ma trận Camera (Camera Matrix) - Placeholder cho Simulation
# Khi dùng thật, bạn phải chạy file calibration.py để lấy số chuẩn
# Format: [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]
CAMERA_MATRIX = np.array([
    [600, 0, 320],  # fx, cx (Giả định cam 640x480)
    [0, 600, 240],  # fy, cy
    [0, 0, 1]
], dtype=float)

DIST_COEFFS = np.zeros((5,1)) # Giả định không méo hình

# --- 5. BẢN ĐỒ TOÀN CỤC (GLOBAL MAP CONFIGURATION) ---
# Định nghĩa vị trí dán mã trong phòng thực tế.
# Hệ tọa độ: X (Ngang), Y (Dọc). Gốc (0,0) tùy bạn chọn (thường là góc phòng).
# Format: ID: (Global_X, Global_Y, Global_Angle_Degree)
GLOBAL_MARKERS = {
    # Mã số 1: Dán ở vạch xuất phát (Gốc tọa độ)
    1: (0.0, 0.0, 0),    
    
    # Mã số 2: Dán cách gốc 2 mét thẳng phía trước
    2: (0.0, 2.0, 0),    
    
    # Mã số 5: Dán ở bức tường bên phải, cách gốc (2m, 2m), xoay 90 độ
    5: (2.0, 2.0, 90)    
}

# --- 6. DỮ LIỆU GIẢ LẬP (SIMULATION INJECTION) ---
# Dùng để test tính năng "Sửa sai vị trí" khi không có mã thật.
# Khi bấm phím tương ứng, Client sẽ gửi dữ liệu này giả vờ như Camera nhìn thấy.
# tvec = [x, y, z] (Khoảng cách từ Camera tới Mã)
SIM_MARKER_KEYS = {
    '1': {
        "id": 1, 
        "tvec": [0.0, 0.0, 1.0],  # <--- Sửa thành [x, y, z]
        "rvec": [0.0, 0.0, 0.0]   # <--- Sửa thành [x, y, z]
    },
    '2': {
        "id": 2, 
        "tvec": [-0.2, 0.0, 0.8], # <--- Sửa thành [x, y, z]
        "rvec": [0.0, 0.0, 0.0]
    },
    '3': {
        "id": 5, 
        "tvec": [0.0, 0.0, 1.5],  # <--- Sửa thành [x, y, z]
        "rvec": [0.0, 0.0, 0.0]
    }
}