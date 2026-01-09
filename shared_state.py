import threading
import math
import numpy as np
import config

class RobotState:
    def __init__(self):
        # Thread Lock: Đảm bảo luồng nhận Socket và luồng gửi Web không đánh nhau
        self.lock = threading.Lock()
        
        # --- TRẠNG THÁI TOÀN CỤC (GLOBAL STATE) ---
        self.x = 0.0      # Mét
        self.y = 0.0      # Mét
        self.z = 0.0      # Mét (Thường bằng 0 trên mặt phẳng)
        self.theta = 0.0  # Radian (Góc hướng đầu xe)
        
        # Dữ liệu điều khiển hiện tại
        self.velocity = 0.0
        self.steering = 0.0
        
        # Debug info
        self.last_marker_id = None

    def update_from_packet(self, packet):
        """
        Hàm chính: Nhận gói tin từ Client (Xe) và cập nhật trạng thái
        packet = {'speed': ..., 'steer': ..., 'aruco': ..., 'timestamp': ...}
        """
        with self.lock:
            # 1. Cập nhật thông số điều khiển
            self.velocity = packet.get('speed', 0.0)
            self.steering = packet.get('steer', 0.0)
            
            # 2. BƯỚC DỰ ĐOÁN (PREDICTION - DEAD RECKONING)
            # Tính toán vị trí mới dựa trên tốc độ (mô hình xe đạp)
            self._apply_bicycle_model(config.DT)
            
            # 3. BƯỚC SỬA SAI (CORRECTION - NẾU THẤY MÃ)
            aruco_data = packet.get('aruco')
            if aruco_data:
                self._correct_position_with_marker(aruco_data)

    def _apply_bicycle_model(self, dt):
        """
        Mô hình Kinematic Bicycle Model để dự đoán chuyển động
        """
        v = self.velocity
        delta = self.steering # Góc lái (Radian)
        L = config.WHEEL_BASE
        
        # Nếu xe chạy chậm hoặc không đánh lái, tính đơn giản
        if abs(delta) < 0.01: 
            self.x += v * math.cos(self.theta) * dt
            self.y += v * math.sin(self.theta) * dt
        else:
            # Nếu có đánh lái, xe đi theo quỹ đạo cong (cung tròn)
            turn_radius = L / math.tan(delta)
            angular_velocity = v / turn_radius
            
            self.x += v * math.cos(self.theta) * dt
            self.y += v * math.sin(self.theta) * dt
            self.theta += angular_velocity * dt
            
        # Chuẩn hóa góc theta về khoảng [-PI, PI]
        self.theta = (self.theta + math.pi) % (2 * math.pi) - math.pi

    def _correct_position_with_marker(self, aruco_data):
        """
        Dùng toán học để quy đổi từ Camera -> Bản đồ toàn cục
        """
        m_id = aruco_data['id']
        
        # Chỉ xử lý nếu mã này có trong Config
        if m_id in config.GLOBAL_MARKERS:
            # 1. Lấy dữ liệu thô từ Camera (tvec = [x, y, z])
            # Lưu ý: tvec này là vị trí của MÃ so với CAMERA
            tvec = aruco_data['tvec'] 
            # tvec[0] = x (lệch phải/trái), tvec[2] = z (khoảng cách xa/gần)
            cam_x = tvec[0]
            cam_z = tvec[2] # Trong OpenCV, Z là trục sâu (Depth)

            # 2. Lấy vị trí Gốc của Mã trên Bản đồ
            g_mx, g_my, g_mangle_deg = config.GLOBAL_MARKERS[m_id]
            g_mangle_rad = math.radians(g_mangle_deg)

            # 3. TÍNH TOÁN TỌA ĐỘ XE (COORDINATE TRANSFORMATION)
            # Công thức:
            # Xe đang đứng đối diện mã -> Góc xe ngược lại góc mã 180 độ (PI)
            # Tuy nhiên cần cộng thêm góc lệch nếu xe không nhìn thẳng vào mã
            
            # Đơn giản hóa cho đồ án (Giả định xe luôn vuông góc hoặc dùng lượng giác cơ bản):
            # Tọa độ xe = Tọa độ Mã + Vector từ Mã tới Xe
            
            # Vector từ Mã -> Xe (Ngược lại với tvec)
            # Nếu Camera thấy Mã ở trước mặt (Z dương), thì Xe đang ở sau lưng Mã (Z âm)
            rel_x = -cam_x  # Lệch trái phải ngược lại
            rel_z = -cam_z  # Lùi lại khoảng cách Z
            
            # Xoay vector (rel_x, rel_z) theo góc của Mã trên bản đồ
            # Công thức quay vector 2D:
            # x' = x*cos(a) - z*sin(a)
            # y' = x*sin(a) + z*cos(a)
            
            vec_x_global = rel_x * math.cos(g_mangle_rad) - rel_z * math.sin(g_mangle_rad)
            vec_y_global = rel_x * math.sin(g_mangle_rad) + rel_z * math.cos(g_mangle_rad)

            # Vị trí mới tuyệt đối
            new_x = g_mx + vec_x_global
            new_y = g_my + vec_y_global
            
            # Góc xe: Mã hướng ra góc A, Xe nhìn vào Mã tức là góc A + 180 độ
            # (Thực tế cần tính thêm rvec từ camera để chính xác góc quay, 
            # nhưng tạm thời dùng góc đối diện để đơn giản hóa correction)
            new_theta = g_mangle_rad + math.pi 

            # 4. CẬP NHẬT (GHI ĐÈ HOẶC LÀM MƯỢT)
            # Ở đây tôi dùng phương pháp "Hard Reset" để bạn thấy rõ hiệu quả khi Demo
            self.x = new_x
            self.y = new_y
            # self.theta = new_theta # (Tùy chọn: Có thể reset góc hoặc không)
            
            self.last_marker_id = m_id
            print(f"🔄 [CORRECTION ID:{m_id}] Reset pos -> ({self.x:.2f}, {self.y:.2f})")

    def get_snapshot(self):
        """Trả về Dictionary để Flask gửi xuống Web"""
        with self.lock:
            return {
                "x": round(self.x, 3),
                "y": round(self.y, 3),
                "z": 0.0,
                "angle": round(math.degrees(self.theta), 2), # Đổi ra độ cho dễ nhìn
                "speed": self.velocity,
                "steer": self.steering,
                "last_marker": self.last_marker_id
            }

# Tạo một biến global instance để server_app.py import
robot_state = RobotState()