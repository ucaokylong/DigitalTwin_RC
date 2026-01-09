# motion_driver.py
# ==============================================================================
# MODULE ĐIỀU KHIỂN ĐẦU VÀO (INPUT DRIVER)
# Chịu trách nhiệm lấy dữ liệu từ Bàn phím (Sim) hoặc Arduino (Real)
# ==============================================================================

import time
import config

# --- LỚP CHA (INTERFACE) ---
class GenericDriver:
    def get_data(self):
        """
        Hàm này phải trả về tuple: (speed, steer)
        - speed: m/s
        - steer: radian
        """
        return 0.0, 0.0

    def get_fake_marker_key(self):
        """
        Chỉ dùng cho SIM: Trả về ký tự '1', '2', '3' nếu người dùng bấm
        """
        return None

    def close(self):
        pass

# ==============================================================================
# 1. SIMULATION DRIVER (DÙNG BÀN PHÍM LAPTOP)
# ==============================================================================
class SimDriver(GenericDriver):
    def __init__(self):
        self.speed = 0.0
        self.steer = 0.0
        self.kb = None
        
        try:
            import keyboard
            self.kb = keyboard
            print("✅ [SIM MODE] Đã tải Driver Bàn phím.")
            print("   -> [W/S]: Tăng/Giảm tốc | [SPACE]: Phanh")
            print("   -> [A/D]: Bẻ lái trái/phải")
            print("   -> [1/2/3]: Giả lập nhìn thấy mã Aruco")
        except ImportError:
            print("⚠️ Lỗi: Chưa cài thư viện 'keyboard'. Hãy chạy: pip install keyboard")

    def get_data(self):
        if self.kb is None:
            return 0.0, 0.0

        # --- XỬ LÝ TỐC ĐỘ (SPEED) ---
        # Tăng tốc từ từ (Simulation quán tính)
        if self.kb.is_pressed('w'):
            self.speed += 0.05
        elif self.kb.is_pressed('s'):
            self.speed -= 0.05
        elif self.kb.is_pressed('space'):
            self.speed = 0.0
        else:
            # Tự động giảm tốc nếu thả tay (Ma sát giả lập)
            self.speed *= 0.95

        # --- XỬ LÝ GÓC LÁI (STEER) ---
        if self.kb.is_pressed('a'):
            self.steer -= 0.05 # Quay trái (Góc âm)
        elif self.kb.is_pressed('d'):
            self.steer += 0.05 # Quay phải (Góc dương)
        else:
            # Tự trả lái về 0 (như lò xo)
            self.steer *= 0.8

        # --- GIỚI HẠN (CLAMP) THEO CONFIG ---
        self.speed = max(-config.MAX_SPEED, min(self.speed, config.MAX_SPEED))
        self.steer = max(-config.MAX_STEER, min(self.steer, config.MAX_STEER))

        # Làm tròn số để log cho đẹp
        return round(self.speed, 2), round(self.steer, 2)

    def get_fake_marker_key(self):
        if self.kb:
            if self.kb.is_pressed('1'): return '1'
            if self.kb.is_pressed('2'): return '2'
            if self.kb.is_pressed('3'): return '3'
        return None

# ==============================================================================
# 2. REAL DRIVER (DÙNG ARDUINO QUA SERIAL/UART)
# ==============================================================================
class RealDriver(GenericDriver):
    def __init__(self, port='/dev/ttyUSB0', baudrate=9600):
        self.ser = None
        self.current_speed = 0.0
        self.current_steer = 0.0
        
        try:
            import serial
            # Timeout=0.1 giúp code không bị treo nếu Arduino chưa gửi gì
            self.ser = serial.Serial(port, baudrate, timeout=0.1)
            print(f"✅ [REAL MODE] Đã kết nối Arduino tại {port} ({baudrate} baud)")
            
            # Xóa bộ đệm cũ để tránh đọc dữ liệu rác
            self.ser.reset_input_buffer()
            
        except Exception as e:
            print(f"❌ [REAL MODE] Lỗi kết nối Serial: {e}")
            print("   -> Kiểm tra lại dây cắm hoặc cổng /dev/tty...")

    def get_data(self):
        if self.ser is None:
            return 0.0, 0.0

        # Đọc dữ liệu từ Arduino nếu có
        if self.ser.in_waiting > 0:
            try:
                # Arduino nên gửi format: "SPEED:0.5,STEER:0.1\n"
                line = self.ser.readline().decode('utf-8').strip()
                
                # Bỏ qua các dòng log debug không đúng format
                if "SPEED" in line and "STEER" in line:
                    # Parse dữ liệu (Cắt chuỗi)
                    parts = line.split(',')
                    # parts[0] -> "SPEED:0.5" -> lấy 0.5
                    v_str = parts[0].split(':')[1]
                    # parts[1] -> "STEER:0.1" -> lấy 0.1
                    s_str = parts[1].split(':')[1]
                    
                    self.current_speed = float(v_str)
                    self.current_steer = float(s_str)
            except Exception:
                # Nếu tín hiệu bị nhiễu hoặc parse lỗi, bỏ qua, giữ giá trị cũ
                pass
                
        return self.current_speed, self.current_steer

    def close(self):
        if self.ser:
            self.ser.close()

# ==============================================================================
# FACTORY FUNCTION (Hàm chọn Driver)
# ==============================================================================
def get_driver(mode):
    if mode == "REAL":
        # Trên Raspberry Pi, cổng thường là /dev/ttyUSB0 hoặc /dev/ttyACM0
        # Trên Windows, cổng thường là COM3, COM4...
        return RealDriver(port='/dev/ttyUSB0') 
    else:
        return SimDriver()