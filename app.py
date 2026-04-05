from flask import Flask, render_template, jsonify, request
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import serial
import serial.tools.list_ports
import time
import threading
import os
import google.generativeai as genai

app = Flask(__name__)

# ── Gemini AI ────────────────────────────────────────────────────────────────
genai.configure(api_key="AIzaSyCUupmACpsiHFuJQ0eY-pOEveMGi1GLjg0")
gemini = genai.GenerativeModel("gemini-2.0-flash")

# ── Sensor data ──────────────────────────────────────────────────────────────
latest_data = {
    "temperature": 0.0,
    "humidity": 0.0,
    "soil_moisture": 0.0,
    "soil_raw": 0,
    "recommended_crop": "—",
    "arduino_connected": False
}

N=90; P=40; K=40; ph=6.5; rainfall=100

# ── Train model ──────────────────────────────────────────────────────────────
model = None
try:
    if os.path.exists("Crop_recommendation.csv"):
        df = pd.read_csv("Crop_recommendation.csv")
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(df[['N','P','K','temperature','humidity','ph','rainfall']], df['label'])
        print("✅ Model trained.")
    else:
        print("❌ Crop_recommendation.csv not found.")
except Exception as e:
    print("❌ Model error:", e)

# ── Find Arduino ─────────────────────────────────────────────────────────────
def find_port():
    for port in ['COM12','COM11','COM10','COM9','COM8','COM7','COM6','COM5','COM4','COM3','COM2','COM1',
                 '/dev/ttyUSB0','/dev/ttyUSB1','/dev/ttyACM0','/dev/ttyACM1']:
        try:
            s = serial.Serial(port, 9600, timeout=2)
            print(f"✅ Arduino on {port}")
            return s
        except:
            pass
    for p in serial.tools.list_ports.comports():
        try:
            s = serial.Serial(p.device, 9600, timeout=2)
            print(f"✅ Arduino on {p.device}")
            return s
        except:
            pass
    return None

arduino = find_port()
if arduino:
    time.sleep(2)
    latest_data["arduino_connected"] = True
else:
    print("⚠️  No Arduino found.")

# ── Background reader ─────────────────────────────────────────────────────────
def reader():
    global arduino
    temp = None
    hum  = None
    while True:
        try:
            if arduino and arduino.is_open:
                raw = arduino.readline()
                if not raw:
                    continue
                try:
                    line = raw.decode('utf-8').strip()
                except:
                    line = raw.decode('latin-1').strip()
                if not line or line.startswith('-'):
                    continue
                print(">>", line)
                if line.startswith("Temperature:"):
                    try:
                        temp = float(line.split(":")[1].strip())
                        latest_data["temperature"] = round(temp, 1)
                    except: pass
                elif line.startswith("Humidity:"):
                    try:
                        hum = float(line.split(":")[1].strip())
                        latest_data["humidity"] = round(hum, 1)
                    except: pass
                elif line.startswith("Soil Moisture:"):
                    try:
                        raw_val = int(float(line.split(":")[1].strip()))
                        latest_data["soil_raw"] = raw_val
                        pct = round((1 - raw_val / 1023) * 100, 1)
                        latest_data["soil_moisture"] = max(0, min(100, pct))
                    except: pass
                if temp is not None and hum is not None and model is not None:
                    pred = model.predict([[N, P, K, temp, hum, ph, rainfall]])
                    latest_data["recommended_crop"] = str(pred[0]).capitalize()
                latest_data["arduino_connected"] = True
            else:
                latest_data.update({
                    "temperature": 0.0, "humidity": 0.0,
                    "soil_moisture": 0.0, "soil_raw": 0,
                    "recommended_crop": "—", "arduino_connected": False
                })
                time.sleep(2)
                arduino = find_port()
                if arduino:
                    time.sleep(2)
                    latest_data["arduino_connected"] = True
        except serial.SerialException:
            print("⚠️  Arduino unplugged")
            latest_data["arduino_connected"] = False
            arduino = None
            time.sleep(3)
        except Exception as e:
            print("⚠️  Error:", e)
            time.sleep(1)

threading.Thread(target=reader, daemon=True).start()

# ── Routes ───────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/sensor-data')
def sensor_data():
    return jsonify(latest_data)

@app.route('/ask-ai', methods=['POST'])
def ask_ai():
    try:
        question = request.json.get('question', '').strip()
        if not question:
            return jsonify({"answer": "Please type a question."})

        d = latest_data
        connected = d['arduino_connected']
        sensor_status = "LIVE - Arduino is connected and sending real data" if connected else "Arduino not connected - showing zero values"

        prompt = f"""You are CropSense AI, an expert smart agriculture assistant embedded in a real-time IoT farming dashboard. You have direct access to live sensor data from the farmer's field.

LIVE SENSOR DATA RIGHT NOW:
- Temperature: {d['temperature']} °C
- Air Humidity: {d['humidity']} %
- Soil Moisture: {d['soil_moisture']} % (raw analog: {d['soil_raw']}/1023)
- ML Model Recommended Crop: {d['recommended_crop']}
- Sensor Status: {sensor_status}

FIELD PARAMETERS (fixed):
- Nitrogen (N): {N} kg/ha
- Phosphorus (P): {P} kg/ha  
- Potassium (K): {K} kg/ha
- Soil pH: {ph}
- Annual Rainfall: {rainfall} mm

SYSTEM INFO:
- ML Model: Random Forest Classifier trained on 2200 samples
- Supported crops: Rice, Maize, Chickpea, Kidney Beans, Pigeon Peas, Moth Beans, Mung Bean, Black Gram, Lentil, Pomegranate, Banana, Mango, Grapes, Watermelon, Muskmelon, Apple, Orange, Papaya, Coconut, Cotton, Jute, Coffee
- Sensors: DHT11 (temperature + humidity), Soil moisture sensor on analog pin A0
- Arduino: reads every 2 seconds, website updates every 1 second

FARMER'S QUESTION: "{question}"

INSTRUCTIONS FOR YOUR ANSWER:
- Always refer to the EXACT live sensor numbers above in your answer
- Give practical, specific farming advice based on those real values
- If asked about the system/project, explain how it works technically
- If asked about a crop, explain if current conditions are suitable for it
- If asked what crop to plant, recommend based on the live data AND explain why
- If soil moisture is 0% (raw=1023), mention the sensor may not be in soil
- Keep answers clear, helpful and 4-6 sentences
- End with one actionable tip the farmer can do right now
- Be friendly and confident"""

        response = gemini.generate_content(prompt)
        return jsonify({"answer": response.text})

    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            return jsonify({"answer": "⚠️ API quota exceeded. Go to aistudio.google.com, create a new API key, and update it in app.py."})
        if "404" in err or "not found" in err.lower():
            return jsonify({"answer": "⚠️ Model not found. Open app.py and change the model name to: gemini-1.5-flash"})
        return jsonify({"answer": f"⚠️ Error: {err}"})

@app.route('/debug')
def debug():
    ports = [f"{p.device} — {p.description}" for p in serial.tools.list_ports.comports()]
    return jsonify({"available_ports": ports, "data": latest_data})

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False, host='0.0.0.0', port=5000)
