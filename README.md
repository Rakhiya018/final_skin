# 🧬 Skin Disease Detector using Deep Learning & Streamlit

A deep learning-powered web application that detects **8 common skin diseases** from an uploaded image using a pre-trained **Convolutional Neural Network (CNN)**. Built with **TensorFlow/Keras** and **Streamlit**, the app provides real-time predictions along with diagnosis information like description, medications, and precautions.

---

## 📸 App Preview

<p align="center">
  <img src="assets/app_interface.png" alt="App Interface" width="700"/>
  <br/>
  <i>Fig 1: Streamlit Interface for Skin Disease Detection</i>
</p>

---

## 🦠 Supported Skin Diseases

The model is trained to identify the following skin conditions:

- ✅ Cellulitis  
- ✅ Impetigo  
- ✅ Athlete's Foot  
- ✅ Nail Fungus  
- ✅ Ringworm  
- ✅ Cutaneous Larva Migrans  
- ✅ Chickenpox  
- ✅ Shingles  

Each prediction includes:
- 🔍 Confidence Score
- 📖 Disease Description
- 💊 Medications
- 🛡️ Precautions

---

## 🧪 Demo Output

<p align="center">
  <img src="assets/result-2.png" alt="Result Example" width="700"/>
  <br/>
  <i>Fig 2: Output with prediction, description, and medical suggestions</i>
</p>

---

## 🧠 How It Works

1. 📤 User uploads an image of a skin condition.  
2. 🧼 The image is resized and normalized.  
3. 🧠 The CNN model predicts the disease.  
4. 🩺 The app displays a prediction with helpful medical information.

---
## 🚀 Live Demo

Click here to try the app: [Skin Disease Detector](https://skin-disease-detector.streamlit.app/)

## ⚠️ Disclaimer

> This tool is for **educational and research purposes only** and is **not a substitute for professional medical diagnosis or treatment**.  
> Always consult a licensed dermatologist for medical advice.

---

## 🛠 Future Features

- 📷 Webcam-based image input  
- 📊 Track patient history and generate PDF reports  
- 🌐 Multi-language support  
- ☁️ Deploy to cloud platforms like Heroku or Streamlit Cloud  

---

## 🤝 Contributing

Contributions are welcome! Feel free to:

- 🍴 Fork the repository  
- 🛠 Create a new branch  
- 🔁 Submit a pull request  

---

## 📜 License

This project is licensed under the **MIT License**.

---

## 🔗 Connect

- 📫 Email: [karthikchitti55@gmail.com](mailto:karthikchitti55@gmail.com)  
- 🌐 GitHub: [github.com/karthikch2630](https://github.com/karthikch2630)


---

## Setup (login, doctors, appointments)

Use Python 3.11 on Windows, inside this folder:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python create_admin.py
streamlit run app.py
```

## Train the model

`python train.py` (needs internet the first time to download MobileNetV2 weights).
The previous model is kept as `skin_disease_model_old.h5`.
