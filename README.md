# 🌱 Smart Crop Recommendation System

> An IoT-powered smart farming web application that uses **live Arduino sensor data**, **Machine Learning**, and **Google Gemini AI** to recommend the best crops and provide farming advice.

---

## 🔗 Live Demo

| Platform | URL |
|----------|-----|
| 🌐 **Live App (ngrok)** | https://wealthiest-prefavorably-billi.ngrok-free.app |
| ☁️ **Cloud Run (GCP)** | https://crop-app-492409.run.app |

> ✅ Click the link above to see the app live — no installation needed!

---

## 📸 Screenshots

> *(Add screenshots of your app here)*

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| 🌡️ **Live Sensor Data** | Real-time temperature, humidity, and soil moisture from Arduino |
| 🤖 **ML Crop Recommendation** | Random Forest model trained on crop dataset |
| 💬 **Gemini AI Chatbot** | Google Gemini-powered farming advice chatbot |
| 🌍 **Public URL** | Accessible from anywhere via ngrok tunnel |
| ☁️ **Cloud Deployed** | Hosted on Google Cloud Run |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | HTML, CSS, JavaScript |
| **Backend** | Python, Flask |
| **ML Model** | Scikit-learn (Random Forest) |
| **AI Chatbot** | Google Gemini API |
| **Hardware** | Arduino (DHT11, Soil Moisture Sensor) |
| **Deployment** | Google Cloud Run, Docker |
| **Public URL** | ngrok |

---

## 📁 Project Structure

```
MY PROJECT/
├── app.py                    # Main Flask application
├── Crop_recommendation.csv   # Dataset for ML model
├── requirements.txt          # Python dependencies
├── Dockerfile                # Docker configuration
└── templates/
    └── index.html            # Frontend UI
```

---

## ⚙️ How It Works

```
Arduino Sensors
     │
     ▼
Serial (USB/COM Port)
     │
     ▼
Flask App (app.py)
     │
     ├──► Random Forest Model ──► Crop Recommendation
     │
     ├──► Gemini AI ──► Farming Chatbot
     │
     └──► ngrok tunnel ──► Public URL
```

1. Arduino reads **temperature**, **humidity**, and **soil moisture**
2. Flask app reads sensor data via **serial port**
3. Data is fed into a **Random Forest ML model**
4. Model predicts the **best crop** to grow
5. **Gemini AI chatbot** answers farming questions
6. All accessible via a **public URL** using ngrok

---

## 🔧 Local Setup

### Prerequisites
- Python 3.x
- Arduino (with DHT11 + Soil Moisture Sensor)
- Arduino IDE (to upload sketch)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/smart-crop-recommendation.git
cd smart-crop-recommendation

# 2. Install dependencies
pip install flask pandas scikit-learn google-generativeai pyserial

# 3. Connect Arduino and check COM port
#    Open Device Manager → Ports (COM & LPT)

# 4. Run the app
python app.py
```

### Access the App

```
Local:  http://localhost:5000
Public: Use ngrok → ngrok http 5000
```

---

## ☁️ Cloud Deployment (Google Cloud Run)

```bash
# Build Docker image
docker build -t crop-app .

# Push to Google Container Registry
docker tag crop-app gcr.io/crop-app-492409/crop-app
docker push gcr.io/crop-app-492409/crop-app

# Deploy to Cloud Run
gcloud run deploy crop-app \
  --image gcr.io/crop-app-492409/crop-app \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

> ⚠️ **Note:** Arduino sensor data only works locally (USB/Serial). Cloud deployment serves the ML and AI features only.

---

## 📊 Dataset

- **File:** `Crop_recommendation.csv`
- **Features:** N, P, K, temperature, humidity, pH, rainfall
- **Target:** Crop label (22 crops)
- **Model:** Random Forest Classifier

---

## 👩‍💻 Author

**Nandini Jadhav**
- 🌱 Built the complete Smart Crop Recommendation System
- Hardware (Arduino), Backend (Flask), ML Model, Cloud Deployment & AI Chatbot

---

## 📄 License

This project is for educational purposes — submitted as part of a college project.

---

## 🙏 Acknowledgements

- [Google Gemini API](https://ai.google.dev/)
- [Scikit-learn](https://scikit-learn.org/)
- [Google Cloud Run](https://cloud.google.com/run)
- [ngrok](https://ngrok.com/)
