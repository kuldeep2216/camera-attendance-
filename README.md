# AI Camera Attendance System 🎥

AI Camera Attendance System is a **real-time facial recognition
attendance system** built with **Django**, **OpenCV**, and
**MediaPipe**.\
The system captures **RTSP camera feeds**, detects faces, identifies
employees using AI models, and logs attendance automatically to a
**PostgreSQL database**.

------------------------------------------------------------------------

## ⚠️ Python Version Requirement

To ensure compatibility with **MediaPipe 0.10.11** and **NumPy 1.26.4**,
you **MUST** use one of the following Python versions:

-   ✅ **Recommended:** Python **3.10.x** or **3.11.x**
-   ❌ **Not Supported:** Python **3.13+**

This restriction exists because **MediaPipe and TensorFlow wheels are
not available for Python 3.13+**.

------------------------------------------------------------------------

# 🚀 Key Features

## 📹 Real-Time RTSP Streaming

Uses a **threaded camera reader** to capture RTSP streams with minimal
latency and smooth processing.

## 👤 Face Detection

Fast and reliable **face detection powered by MediaPipe**.

## 🧠 Facial Recognition

Uses **DeepFace with Facenet512 embeddings** to accurately identify
employees.

## 🔒 3-Strike Validation System

Prevents false positives by requiring **3 consecutive successful
matches** before marking attendance.

## 🌐 Django Backend

Provides a **powerful backend system with Django and Django REST
Framework** to manage employee data and attendance logs.

## 🗄 PostgreSQL Database

Secure and scalable **PostgreSQL database** for storing employee
profiles and attendance records.

------------------------------------------------------------------------

# 🛠 Tech Stack

## Backend & Framework

-   Python
-   Django
-   Django REST Framework

## AI & Computer Vision

-   OpenCV
-   MediaPipe
-   DeepFace
-   TensorFlow

## Database & Tools

-   PostgreSQL
-   Git
-   GitHub

------------------------------------------------------------------------

# 📁 Project Structure

    camera-attendance/
    │
    ├── main_engine.py            # Core AI engine handling camera streams & recognition
    │
    ├── apps/
    │   ├── attendance/           # Attendance logging and management
    │   └── employees/            # Employee profile and image management
    │
    ├── vision_engine/            # Face detection & recognition modules
    │
    ├── media/
    │   └── employee_references/  # Stored employee face images
    │
    ├── requirements.txt          # Python dependencies
    └── manage.py                 # Django management script

------------------------------------------------------------------------

# ⚙️ Installation & Setup

## 1️⃣ Clone the Repository

``` bash
git clone https://github.com/kuldeep2216/camera-attendance-.git
cd camera-attendance-
```

------------------------------------------------------------------------

## 2️⃣ Create Virtual Environment

Use **Python 3.11** for best compatibility.

``` bash
python -m venv venv
```

Activate the environment:

### Windows

``` bash
.\venv\Scripts\activate
```

### Linux / Mac

``` bash
source venv/bin/activate
```

------------------------------------------------------------------------

## 3️⃣ Install Dependencies

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

## 4️⃣ Database Setup

Install **PostgreSQL** and create a database named:

    attendance_db

Update credentials inside:

    core/settings.py

``` python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'attendance_db',
        'USER': 'postgres',
        'PASSWORD': 'Your_Postgres_Password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

------------------------------------------------------------------------

## 5️⃣ Run Migrations

``` bash
python manage.py makemigrations
python manage.py migrate
```

------------------------------------------------------------------------

# ▶️ Running the Project

## Start Django Backend (Terminal 1)

``` bash
python manage.py runserver 8051
```

------------------------------------------------------------------------

## Start AI Vision Engine (Terminal 2)

``` bash
python main_engine.py
```

------------------------------------------------------------------------

# 📷 Adding Employee Images

Add employee reference images inside:

    media/employee_references/

These images will be used by the AI engine for **face recognition
training**.

------------------------------------------------------------------------

# ⚙️ Configuration

You can modify the camera settings inside:

    main_engine.py

Example:

``` python
RTSP_URL = "your_rtsp_link_here"
COOLDOWN_SECONDS = 10
```

-   **RTSP_URL** → Your IP camera or CCTV RTSP link\
-   **COOLDOWN_SECONDS** → Delay between repeated attendance logs

------------------------------------------------------------------------

# 📊 System Workflow

1️⃣ Camera captures **RTSP video stream**\
2️⃣ **MediaPipe** detects faces in frames\
3️⃣ **DeepFace** extracts face embeddings\
4️⃣ System compares embeddings with stored employee images\
5️⃣ If **3 matches occur consecutively**, attendance is logged\
6️⃣ Data is stored in **PostgreSQL via Django backend**

------------------------------------------------------------------------

# 🔮 Future Improvements

-   Email / WhatsApp attendance notifications\
-   Multi-camera support\
-   Face mask detection\
-   Web dashboard for live camera monitoring\
-   Docker deployment support

------------------------------------------------------------------------

# 👨‍💻 Author

**Kuldeep Bhanderi**

GitHub:\
https://github.com/kuldeep2216

------------------------------------------------------------------------

# ⭐ Support

If you find this project useful, please consider **starring the
repository ⭐ on GitHub**.
