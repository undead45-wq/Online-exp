from flask import Flask, request, jsonify
import sqlite3
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_PATH = 'expiry_control.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS expiry_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        enabled INTEGER DEFAULT 0,
        header_text TEXT DEFAULT 'MOD EXPIRED',
        message_text TEXT DEFAULT 'This mod has been disabled. Please check for updates.',
        button_text TEXT DEFAULT 'UPDATE',
        button_url TEXT DEFAULT 'https://t.me/lunar_ofc',
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    c.execute("SELECT * FROM expiry_settings LIMIT 1")
    if not c.fetchone():
        c.execute("INSERT INTO expiry_settings (enabled) VALUES (0)")
    conn.commit()
    conn.close()

@app.route('/api/expiry', methods=['GET'])
def get_expiry():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT enabled, header_text, message_text, button_text, button_url FROM expiry_settings ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    
    if row:
        return jsonify({
            'success': True,
            'enabled': row[0] == 1,
            'header_text': str(row[1]) if row[1] else "MOD EXPIRED",
            'message_text': str(row[2]) if row[2] else "This mod has been disabled. Please check for updates.",
            'button_text': str(row[3]) if row[3] else "UPDATE",
            'button_url': str(row[4]) if row[4] else "https://t.me/lunar_ofc"
        })
    return jsonify({'success': False})

@app.route('/api/expiry', methods=['POST'])
def update_expiry():
    data = request.json
    enabled = 1 if data.get('enabled') else 0
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""UPDATE expiry_settings SET 
        enabled = ?,
        header_text = ?,
        message_text = ?,
        button_text = ?,
        button_url = ?,
        updated_at = CURRENT_TIMESTAMP
    """, [
        enabled,
        str(data.get('header_text', 'MOD EXPIRED')),
        str(data.get('message_text', 'This mod has been disabled. Please check for updates.')),
        str(data.get('button_text', 'UPDATE')),
        str(data.get('button_url', 'https://t.me/lunar_ofc'))
    ])
    
    if c.rowcount == 0:
        c.execute("""INSERT INTO expiry_settings (enabled, header_text, message_text, button_text, button_url) 
            VALUES (?, ?, ?, ?, ?)""", [
            enabled,
            str(data.get('header_text', 'MOD EXPIRED')),
            str(data.get('message_text', 'This mod has been disabled. Please check for updates.')),
            str(data.get('button_text', 'UPDATE')),
            str(data.get('button_url', 'https://t.me/lunar_ofc'))
        ])
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/')
def index():
    return '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LUNAR OFC - EXPIRY CONTROL</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            min-height: 100vh;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a0a1a 50%, #0a0a0a 100%);
            font-family: 'Segoe UI', monospace;
            padding: 20px;
        }
        .container { max-width: 600px; margin: 0 auto; }
        .header {
            text-align: center;
            padding: 30px;
            background: rgba(10,10,15,0.9);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            margin-bottom: 30px;
            border: 1px solid rgba(255,51,153,0.3);
        }
        .header h1 {
            font-size: 48px;
            background: linear-gradient(135deg, #fff 0%, #ff3399 50%, #ff6699 100%);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }
        .card {
            background: rgba(10,10,15,0.9);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            padding: 30px;
            margin-bottom: 20px;
            border: 1px solid rgba(255,51,153,0.3);
        }
        .card h2 { color: #ff3399; margin-bottom: 20px; }
        .toggle-switch {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 15px;
            background: rgba(0,0,0,0.4);
            border-radius: 16px;
            margin-bottom: 20px;
        }
        .switch {
            position: relative;
            display: inline-block;
            width: 60px;
            height: 34px;
        }
        .switch input { opacity: 0; width: 0; height: 0; }
        .slider {
            position: absolute;
            cursor: pointer;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: #333;
            transition: 0.3s;
            border-radius: 34px;
        }
        .slider:before {
            position: absolute;
            content: "";
            height: 26px;
            width: 26px;
            left: 4px;
            bottom: 4px;
            background-color: white;
            transition: 0.3s;
            border-radius: 50%;
        }
        input:checked + .slider { background: linear-gradient(135deg, #ff3399, #ff6699); }
        input:checked + .slider:before { transform: translateX(26px); }
        .input-group { margin-bottom: 20px; }
        label {
            display: block;
            color: #ff3399;
            font-size: 12px;
            text-transform: uppercase;
            margin-bottom: 8px;
        }
        input, textarea {
            width: 100%;
            padding: 12px;
            background: rgba(0,0,0,0.4);
            border: 1px solid rgba(255,51,153,0.3);
            border-radius: 12px;
            color: white;
            outline: none;
        }
        button {
            width: 100%;
            background: linear-gradient(135deg, #ff3399, #ff6699);
            border: none;
            color: white;
            padding: 14px;
            border-radius: 12px;
            font-weight: bold;
            cursor: pointer;
            margin-top: 10px;
        }
        .success {
            background: rgba(51,255,102,0.2);
            border: 1px solid #33ff66;
            color: #33ff66;
            padding: 10px;
            border-radius: 8px;
            margin-top: 10px;
            text-align: center;
        }
        .preview {
            background: rgba(0,0,0,0.6);
            border-radius: 16px;
            padding: 20px;
            text-align: center;
        }
        .preview-box {
            background: rgba(0,0,0,0.8);
            border-radius: 12px;
            padding: 20px;
        }
        .preview-box .title { color: #ff3333; font-size: 24px; font-weight: bold; margin-bottom: 10px; }
        .preview-box .message { color: white; margin-bottom: 15px; }
        .preview-button {
            display: inline-block;
            background: linear-gradient(135deg, #ff3399, #ff6699);
            padding: 10px 20px;
            border-radius: 8px;
            color: white;
            text-decoration: none;
        }
        .status {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: rgba(0,0,0,0.8);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 12px;
            color: #ff3399;
            border: 1px solid rgba(255,51,153,0.3);
        }
        .hidden { display: none; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header"><h1>🌙 LUNAR OFC</h1><p>EXPIRY CONTROL DASHBOARD</p></div>
        <div class="card">
            <h2>⚠️ EXPIRY SETTINGS</h2>
            <div class="toggle-switch">
                <span style="color:white;">Enable Expiry Dialog</span>
                <label class="switch"><input type="checkbox" id="expiryToggle"><span class="slider"></span></label>
            </div>
            <div class="input-group"><label>📢 HEADER TEXT</label><input type="text" id="headerText" placeholder="MOD EXPIRED"></div>
            <div class="input-group"><label>💬 MESSAGE TEXT</label><textarea id="messageText" rows="3" placeholder="This mod has been disabled. Please check for updates."></textarea></div>
            <div class="input-group"><label>🔘 BUTTON TEXT</label><input type="text" id="buttonText" placeholder="UPDATE"></div>
            <div class="input-group"><label>🔗 BUTTON URL</label><input type="text" id="buttonUrl" placeholder="https://t.me/lunar_ofc"></div>
            <button onclick="saveSettings()">💾 SAVE SETTINGS</button>
            <div id="saveMessage" class="hidden"></div>
        </div>
        <div class="card"><h2>👁️ PREVIEW</h2>
            <div class="preview"><div class="preview-box">
                <div class="title" id="previewTitle">MOD EXPIRED</div>
                <div class="message" id="previewMessage">This mod has been disabled. Please check for updates.</div>
                <a href="#" id="previewButton" class="preview-button" target="_blank">UPDATE</a>
            </div></div>
        </div>
    </div>
    <div class="status" id="status">🟢 SYSTEM READY</div>
    <script>
        async function loadSettings() {
            const res = await fetch('/api/expiry');
            const data = await res.json();
            if(data.success){
                document.getElementById('expiryToggle').checked = data.enabled;
                document.getElementById('headerText').value = data.header_text;
                document.getElementById('messageText').value = data.message_text;
                document.getElementById('buttonText').value = data.button_text;
                document.getElementById('buttonUrl').value = data.button_url;
                updatePreview();
            }
        }
        function updatePreview(){
            document.getElementById('previewTitle').innerText = document.getElementById('headerText').value || 'MOD EXPIRED';
            document.getElementById('previewMessage').innerText = document.getElementById('messageText').value || 'This mod has been disabled.';
            document.getElementById('previewButton').innerText = document.getElementById('buttonText').value || 'UPDATE';
            document.getElementById('previewButton').href = document.getElementById('buttonUrl').value || 'https://t.me/lunar_ofc';
        }
        async function saveSettings(){
            const data = {
                enabled: document.getElementById('expiryToggle').checked,
                header_text: document.getElementById('headerText').value,
                message_text: document.getElementById('messageText').value,
                button_text: document.getElementById('buttonText').value,
                button_url: document.getElementById('buttonUrl').value
            };
            const res = await fetch('/api/expiry', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
            const result = await res.json();
            if(result.success){
                document.getElementById('saveMessage').className = 'success';
                document.getElementById('saveMessage').innerHTML = '✅ Settings saved!';
                document.getElementById('saveMessage').classList.remove('hidden');
                setTimeout(()=>document.getElementById('saveMessage').classList.add('hidden'),3000);
                loadSettings();
            }
        }
        document.getElementById('headerText').oninput = updatePreview;
        document.getElementById('messageText').oninput = updatePreview;
        document.getElementById('buttonText').oninput = updatePreview;
        document.getElementById('buttonUrl').oninput = updatePreview;
        loadSettings();
    </script>
</body>
</html>
    '''

if __name__ == '__main__':
    init_db()
    # Delete old database to reset
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()
    print('🌙 LUNAR OFC EXPIRY CONTROL running on http://localhost:5000')
    app.run(host='0.0.0.0', port=5000, debug=False)