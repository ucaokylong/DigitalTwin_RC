# server_app.py
# ==============================================================================
# SERVER TRUNG TÂM (FLASK + SOCKET.IO)
# Nhiệm vụ: Nhận dữ liệu từ Xe -> Cập nhật State -> Đẩy lên Web
# ==============================================================================

from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import json
import logging

# Import các module hệ thống
import config
from shared_state import robot_state

# Tắt log rác của Flask để terminal gọn gàng
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)
# cors_allowed_origins='*' để tránh lỗi chặn kết nối mạng LAN
socketio = SocketIO(app, cors_allowed_origins='*')

@app.route('/')
def index():
    """Trả về giao diện Dashboard 3D"""
    return render_template('index.html')

# --- SỰ KIỆN SOCKET ---

@socketio.on('connect')
def handle_connect():
    print("✅ [SERVER] Có thiết bị vừa kết nối (Web hoặc Xe)!")

@socketio.on('car_update')
def handle_car_update(json_data):
    """
    Nhận gói tin JSON từ client_app.py
    """
    try:
        # 1. Parse dữ liệu
        data = json.loads(json_data)
        
        # 2. Đưa vào 'Bộ não trung tâm' để xử lý (Fusion/Correction)
        robot_state.update_from_packet(data)
        
        # 3. Lấy trạng thái mới nhất (đã tính toán xong)
        current_state = robot_state.get_snapshot()
        
        # 4. Bắn ngược lại cho Giao diện Web (Broadcast=True để mọi tab đều thấy)
        emit('web_display_update', current_state, broadcast=True)
        
        # In log nhịp tim (tùy chọn)
        # print(f"Update: {current_state}")
        
    except Exception as e:
        print(f"❌ Lỗi xử lý gói tin: {e}")

if __name__ == '__main__':
    print(f"🚀 SERVER ĐANG CHẠY TẠI: http://{config.SERVER_IP}:{config.SERVER_PORT}")
    print("   -> Hãy mở trình duyệt và truy cập địa chỉ trên.")
    socketio.run(app, host='0.0.0.0', port=config.SERVER_PORT)