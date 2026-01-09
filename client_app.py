# client_app.py
# ==============================================================================
# CLIENT ỨNG DỤNG (CHẠY TRÊN XE HOẶC LAPTOP GIẢ LẬP)
# Nhiệm vụ: Đọc cảm biến -> Đóng gói JSON -> Gửi qua Wifi
# ==============================================================================

import socketio
import time
import json
import cv2
import cv2.aruco as aruco
import numpy as np

# Import các module tự viết
import config
from motion_driver import get_driver

# --- KHỞI TẠO HỆ THỐNG ---
print(f"--- KHỞI ĐỘNG CLIENT (MODE: {config.RUN_MODE}) ---")

# 1. Kết nối Mạng (Socket.IO)
sio = socketio.Client()

# 2. Khởi tạo Driver điều khiển (Phím hoặc Arduino)
driver = get_driver(config.RUN_MODE)

# 3. Khởi tạo Camera & Aruco
# Lưu ý: cv2.CAP_V4L2 giúp Pi nhận driver camera tốt hơn
if config.RUN_MODE == "REAL":
    cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
else:
    cap = cv2.VideoCapture(0) # Laptop Webcam

# Cấu hình Aruco Dictionary
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
parameters = aruco.DetectorParameters()

# Load thông số Camera từ Config (đã Calib hoặc giả định)
camera_matrix = config.CAMERA_MATRIX
dist_coeffs = config.DIST_COEFFS

# --- CÁC HÀM XỬ LÝ SỰ KIỆN MẠNG ---
@sio.event
def connect():
    print("✅ Đã kết nối thành công tới Server!")

@sio.event
def disconnect():
    print("❌ Mất kết nối tới Server.")

# --- VÒNG LẶP CHÍNH (MAIN LOOP) ---
def main():
    # Xây dựng địa chỉ Server
    server_url = f"http://{config.SERVER_IP}:{config.SERVER_PORT}"
    print(f"📡 Đang kết nối tới: {server_url} ...")
    
    try:
        # transports=['websocket'] -> BẮT BUỘC để giảm độ trễ tối đa
        sio.connect(server_url, transports=['websocket'])
    except Exception as e:
        print(f"⚠️ Không thể kết nối Server: {e}")
        print("   -> Hãy chắc chắn file 'server_app.py' đang chạy!")
        return

    print("🚀 Hệ thống bắt đầu hoạt động...")
    
    while True:
        start_time = time.time()

        # ==========================================================
        # BƯỚC 1: ĐỌC DỮ LIỆU CHUYỂN ĐỘNG (SPEED/STEER)
        # ==========================================================
        speed, steer = driver.get_data()

        # ==========================================================
        # BƯỚC 2: XỬ LÝ HÌNH ẢNH (VISION)
        # ==========================================================
        detected_aruco_data = None
        
        # Đọc hình từ Camera
        ret, frame = cap.read()
        if ret:
            # Chuyển sang ảnh xám để nhẹ máy và dễ nhận diện
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Tìm mã Aruco
            corners, ids, rejected = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)
            
            if ids is not None:
                # Tính toán Pose (Vị trí 3D) của các mã tìm thấy
                rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(
                    corners, config.MARKER_SIZE, camera_matrix, dist_coeffs
                )
                
                # --- LOGIC CHỌN MÃ ---
                # Hiện tại chọn mã đầu tiên thấy được. 
                # Nâng cấp sau: Chọn mã gần nhất hoặc mã có ID trong Config.
                for i in range(len(ids)):
                    current_id = int(ids[i][0])
                    
                    if current_id in config.GLOBAL_MARKERS:
                        # Đóng gói dữ liệu Vision
                        detected_aruco_data = {
                            "id": current_id,
                            # numpy array không gửi qua mạng được, phải .tolist()
                            "tvec": tvecs[i].flatten().tolist(), 
                            "rvec": rvecs[i].flatten().tolist()
                        }
                        
                        # Vẽ khung vuông lên hình để Debug (Chỉ hiện ở SIM mode)
                        if config.RUN_MODE == "SIM":
                            aruco.drawDetectedMarkers(frame, corners, ids)
                            # Vẽ trục tọa độ XYZ lên mã
                            cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs, rvecs[i], tvecs[i], 0.05)
                        
                        break # Chỉ lấy 1 mã rồi thoát vòng lặp
        
        # ==========================================================
        # BƯỚC 3: LOGIC "HYBRID" (GIẢ LẬP MÃ BẰNG PHÍM)
        # ==========================================================
        # Nếu đang chạy SIM và không thấy mã thật, cho phép bấm phím 1,2,3 để test
        if config.RUN_MODE == "SIM":
            fake_key = driver.get_fake_marker_key()
            if fake_key and fake_key in config.SIM_MARKER_KEYS:
                print(f"⚡ [INJECT] Giả lập tín hiệu mã từ phím {fake_key}")
                detected_aruco_data = config.SIM_MARKER_KEYS[fake_key]
            
            # Hiển thị cửa sổ Camera trên Laptop
            if ret:
                cv2.imshow("Client Camera (Debug)", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        # ==========================================================
        # BƯỚC 4: ĐÓNG GÓI VÀ GỬI (PACK & EMIT)
        # ==========================================================
        packet = {
            "speed": speed,
            "steer": steer,
            "aruco": detected_aruco_data,
            "timestamp": time.time()
        }
        
        # Gửi dữ liệu đi
        sio.emit('car_update', json.dumps(packet))
        
        # In log debug ra console (Ghi đè dòng cũ cho gọn)
        # status = "ID: " + str(packet['aruco']['id']) if packet['aruco'] else "Looking..."
        # print(f"\r📤 Speed:{speed:.2f} | Steer:{steer:.2f} | Vision: {status}    ", end="")

        # ==========================================================
        # BƯỚC 5: ĐỒNG BỘ THỜI GIAN (SYNC LOOP)
        # ==========================================================
        # Đảm bảo vòng lặp chạy đúng tần số DT (ví dụ 0.05s)
        # Nếu chạy quá nhanh thì ngủ bớt, nếu quá chậm thì chạy tiếp ngay
        elapsed = time.time() - start_time
        sleep_time = max(0, config.DT - elapsed)
        time.sleep(sleep_time)

    # Dọn dẹp khi thoát
    cap.release()
    cv2.destroyAllWindows()
    driver.close()
    sio.disconnect()

if __name__ == '__main__':
    main()