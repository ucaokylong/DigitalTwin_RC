import cv2
import numpy as np
import json

# CẤU HÌNH BÀN CỜ (Thay đổi tùy theo hình bạn in)
# Số giao điểm bên trong (Hàng ngang, Hàng dọc)
CHECKERBOARD = (9, 6) 
SQUARE_SIZE = 0.025 # Kích thước mỗi ô vuông (đơn vị mét) - Ví dụ 2.5cm

criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# Mảng lưu trữ điểm 3D ngoài đời và điểm 2D trên ảnh
objpoints = [] # 3d point in real world space
imgpoints = [] # 2d points in image plane.

# Tạo lưới tọa độ giả định cho bàn cờ
objp = np.zeros((1, CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)
objp[0,:,:2] = np.mgrid[0:CHECKERBOARD[0], 0:CHECKERBOARD[1]].T.reshape(-1, 2)
objp = objp * SQUARE_SIZE

cap = cv2.VideoCapture(0) # Mở Webcam laptop

print("--- HƯỚNG DẪN ---")
print("1. Đưa bàn cờ vào camera.")
print("2. Bấm 'C' để chụp (Cần khoảng 10-15 tấm ở các góc khác nhau).")
print("3. Bấm 'Q' để kết thúc và tính toán.")

count = 0
while True:
    ret, frame = cap.read()
    if not ret: break
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Tìm góc bàn cờ
    ret, corners = cv2.findChessboardCorners(gray, CHECKERBOARD, 
                                             cv2.CALIB_CB_ADAPTIVE_THRESH + 
                                             cv2.CALIB_CB_FAST_CHECK + 
                                             cv2.CALIB_CB_NORMALIZE_IMAGE)
    
    display_frame = frame.copy()
    
    if ret == True:
        cv2.drawChessboardCorners(display_frame, CHECKERBOARD, corners, ret)
        cv2.putText(display_frame, "FOUND!", (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.putText(display_frame, f"Captured: {count}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cv2.imshow('Calibration', display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('c') and ret == True:
        objpoints.append(objp)
        imgpoints.append(corners)
        count += 1
        print(f"Đã chụp tấm thứ {count}")
        
    elif key == ord('q'):
        print("Đang tính toán... Đợi chút...")
        break

cap.release()
cv2.destroyAllWindows()

# BẮT ĐẦU TÍNH TOÁN MA TRẬN
if count > 0:
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)
    
    print("\n--- KẾT QUẢ CALIBRATION ---")
    print("Camera Matrix (Copy cái này vào config.py):")
    print(np.array_repr(mtx))
    print("\nDistortion Coefficients (Copy cái này vào config.py):")
    print(np.array_repr(dist))
    
    # Có thể lưu ra file json để load tự động nếu muốn
else:
    print("Chưa chụp đủ ảnh!")