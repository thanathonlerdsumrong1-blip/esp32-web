from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# เก็บสถานะเริ่มต้นเป็น OFF
device_status = "OFF"

@app.route('/')
def index():
    return render_template('index.html', status=device_status)

# API สำหรับรับค่าการกดปุ่มจากหน้าเว็บ (กดปุ่มไหน เปลี่ยนค่านั้นทันที)
@app.route('/api/control', methods=['POST'])
def control():
    global device_status
    data = request.get_json()
    if 'status' in data:
        device_status = data['status'].upper()
        return jsonify({"success": True, "status": device_status})
    return jsonify({"success": False, "error": "Invalid data"}), 400

# API สำหรับให้ ESP32 วิ่งมาเช็กสถานะล่าสุด
@app.route('/api/get-status', methods=['GET'])
def get_status():
    return jsonify({"status": device_status})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)