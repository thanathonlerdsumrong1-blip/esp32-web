from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# ตัวแปรเก็บสถานะหลอดไฟปัจจุบัน (เริ่มต้นเป็น "OFF")
current_led_status = "OFF"

# หน้าตาเว็บไซต์ (HTML แบบย่อในตัว ไม่ต้องสร้างไฟล์ templates แยกให้วุ่นวาย)
HTML_PAGE = """
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <title>DEMO ESP32</title>
    <style>
        body { font-family: sans-serif; text-align: center; background-color: #f4f4f9; padding-top: 50px; }
        .card { background: white; padding: 20px; border-radius: 10px; display: inline-block; box-shadow: 0px 4px 8px rgba(0,0,0,0.1); }
        .btn-on { background-color: #28a745; color: white; padding: 15px 30px; font-size: 18px; border: none; border-radius: 5px; cursor: pointer; text-decoration: none; display: inline-block; margin: 10px;}
        .btn-off { background-color: #dc3545; color: white; padding: 15px 30px; font-size: 18px; border: none; border-radius: 5px; cursor: pointer; text-decoration: none; display: inline-block; margin: 10px;}
        .status { font-size: 20px; font-weight: bold; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="card">
        <h1>DEMO ESP32 IoT</h1>
        <p>ระบบควบคุมอุปกรณ์ผ่านคลาวด์</p>
        <hr>
        <h3>ควบคุมหลอดไฟ ESP32</h3>
        <a href="/turn/ON" class="btn-on">เปิดไฟ (ON)</a>
        <a href="/turn/OFF" class="btn-off">ปิดไฟ (OFF)</a>
        <div class="status">สถานะปัจจุบัน: <span style="color: {{ 'green' if status == 'ON' else 'red' }}">{{ status }}</span></div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE, status=current_led_status)

# ปุ่มกดสั่งงานจากหน้าเว็บ
@app.route('/turn/<action>')
def turn(action):
    global current_led_status
    if action in ['ON', 'OFF']:
        current_led_status = action
    return index()

# 📌 จุดที่ ESP32 จะวิ่งเข้ามาดึงข้อมูลสถานะ (อันนี้แหละที่แก้ปัญหา Error 404)
@app.route('/status')
def status():
    return jsonify({"status": current_led_status})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
