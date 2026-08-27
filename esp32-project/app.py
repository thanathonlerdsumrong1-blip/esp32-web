from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# ตัวแปรเก็บสถานะหลอดไฟปัจจุบัน (เริ่มต้นเป็น "OFF")
current_led_status = "OFF"

# โค้ดหน้าเว็บตัวเดิม แต่ปรับจูน JavaScript ให้ส่งข้อมูลและอัปเดตไวขึ้น
HTML_PAGE = """
<!DOCTYPE html>
<html lang="th">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DEMO ESP32 - ควบคุมอุปกรณ์</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        body { background-color: #f0f2f5; color: #333; }

        .hero-banner {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
            color: white;
            text-align: center;
            padding: 50px 20px;
        }
        .hero-banner h1 { font-size: 2.5rem; margin-bottom: 10px; letter-spacing: 2px; }
        .hero-banner p { font-size: 1rem; color: #94a3b8; }

        .container { max-width: 900px; margin: -30px auto 40px auto; padding: 0 20px; position: relative; }
        
        .category-tabs {
            background-color: #0f172a;
            border-radius: 12px;
            display: flex;
            justify-content: center;
            padding: 10px;
            gap: 10px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }
        .tab-btn {
            background: transparent;
            border: none;
            color: #94a3b8;
            padding: 12px 24px;
            font-size: 1rem;
            font-weight: bold;
            cursor: pointer;
            border-radius: 8px;
            transition: all 0.3s ease;
        }
        .tab-btn.active, .tab-btn:hover { background-color: #1e40af; color: white; }

        .content-box {
            background: white;
            border-radius: 0 0 12px 12px;
            padding: 30px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            min-height: 250px;
            display: none;
        }
        .content-box.active { display: block; }

        .device-card {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 20px;
            border-radius: 10px;
            margin-top: 15px;
        }
        .device-info h3 { font-size: 1.2rem; color: #1e293b; margin-bottom: 5px; }
        .device-info p { font-size: 0.9rem; color: #64748b; }

        .btn-group { display: flex; gap: 10px; }
        .control-btn {
            padding: 10px 20px;
            font-size: 1rem;
            font-weight: bold;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            color: white;
            transition: 0.2s;
        }
        .btn-off { background-color: #ef4444; }
        .btn-off.active { background-color: #dc2626; box-shadow: 0 0 10px rgba(239, 68, 68, 0.5); }
        
        .btn-on { background-color: #22c55e; }
        .btn-on.active { background-color: #16a34a; box-shadow: 0 0 10px rgba(34, 197, 94, 0.5); }

        .status-indicator { margin-top: 15px; font-size: 0.95rem; font-weight: bold; }
    </style>
</head>
<body>

    <div class="hero-banner">
        <h1>DEMO ESP32</h1>
        <p>ระบบควบคุมอุปกรณ์ IoT แบบเรียลไทม์ผ่านคลาวด์</p>
    </div>

    <div class="container">
        <div class="category-tabs">
            <button class="tab-btn active" onclick="switchTab(event, 'blink-section')">💡 ไฟกระพริบ</button>
            <button class="tab-btn" onclick="switchTab(event, 'other-section')">🔌 อุปกรณ์อื่นๆ (เร็วๆ นี้)</button>
        </div>

        <div id="blink-section" class="content-box active">
            <h2>หมวดหมู่: ควบคุมหลอดไฟ ESP32</h2>
            <p style="color: #64748b; margin-top: 5px;">กดปุ่มเพื่อสั่งเปิดหรือปิดหลอดไฟบนบอร์ดแบบเรียลไทม์</p>

            <div class="device-card">
                <div class="device-info">
                    <h3>LED บนบอร์ด (GPIO 2)</h3>
                    <p>กดปุ่มสีเขียวเพื่อเปิดไฟ / กดปุ่มสีแดงเพื่อปิดไฟ</p>
                </div>
                <div class="btn-group">
                    <button id="btn-on" class="control-btn btn-on {{ 'active' if status == 'ON' else '' }}" onclick="sendControl('ON')">เปิดไฟ (ON)</button>
                    <button id="btn-off" class="control-btn btn-off {{ 'active' if status == 'OFF' else '' }}" onclick="sendControl('OFF')">ปิดไฟ (OFF)</button>
                </div>
            </div>
            <div class="status-indicator">
                สถานะปัจจุบันบนคลาวด์: <span id="live-status" style="color: {{ '#22c55e' if status == 'ON' else '#ef4444' }};">{{ status }}</span>
            </div>
        </div>

        <div id="other-section" class="content-box">
            <h2>หมวดหมู่อื่นๆ</h2>
            <p style="color: #64748b; margin-top: 10px;">กำลังพัฒนาเพิ่มฟีเจอร์เซ็นเซอร์และรีเลย์ตัวอื่นๆ ครับ...</p>
        </div>
    </div>

    <script>
        function switchTab(evt, sectionId) {
            let boxes = document.getElementsByClassName('content-box');
            for (let box of boxes) { box.classList.remove('active'); }

            let tabs = document.getElementsByClassName('tab-btn');
            for (let tab of tabs) { tab.classList.remove('active'); }

            document.getElementById(sectionId).classList.add('active');
            evt.currentTarget.classList.add('active');
        }

        function sendControl(action) {
            // เปลี่ยนหน้าตา UI ทันที ไม่ต้องรอรีเฟรช เพื่อความไว
            updateUI(action);

            fetch('/api/control', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ status: action })
            })
            .then(res => res.json())
            .then(data => {
                if(data.success) { updateUI(data.status); }
            });
        }

        function updateUI(status) {
            const statusText = document.getElementById('live-status');
            const btnOn = document.getElementById('btn-on');
            const btnOff = document.getElementById('btn-off');

            statusText.innerText = status;

            if (status === 'ON') {
                statusText.style.color = '#22c55e';
                btnOn.classList.add('active');
                btnOff.classList.remove('active');
            } else {
                statusText.style.color = '#ef4444';
                btnOff.classList.add('active');
                btnOn.classList.remove('active');
            }
        }

        // ปรับให้ดึงค่าเช็กสถานะไวขึ้นทุกๆ 1 วินาที
        setInterval(() => {
            fetch('/api/get-status')
            .then(res => res.json())
            .then(data => { updateUI(data.status); });
        }, 1000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE, status=current_led_status)

@app.route('/api/control', methods=['POST'])
def api_control():
    global current_led_status
    data = request.get_json()
    if data and 'status' in data:
        action = data['status']
        if action in ['ON', 'OFF']:
            current_led_status = action
    return jsonify({"success": True, "status": current_led_status})

@app.route('/api/get-status')
def api_get_status():
    return jsonify({"status": current_led_status})

@app.route('/status')
def status():
    return jsonify({"status": current_led_status})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
