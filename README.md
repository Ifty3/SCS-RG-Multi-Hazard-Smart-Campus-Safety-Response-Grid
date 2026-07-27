# 🚨 SCS-RG: Multi-Hazard Smart Campus Safety & Response Grid

> **RoboFusion 1.0 Techathon Project**
> **Repository:** `SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid`

---

# 📌 Project Information

| Field             | Value                                                    |
| ----------------- | -------------------------------------------------------- |
| **Project Name**  | SCS-RG (Smart Campus Safety & Response Grid)             |
| **Repository**    | SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid    |
| **Team Name**     | *Team_zero*                                         |
| **Event**         | RoboFusion 1.0 Techathon                                 |
| **Track**         | Track A (Physical Hardware) / Track B (Wokwi Simulation) |
| **Backend**       | FastAPI (Python 3.10+)                                   |
| **Frontend**      | HTML5 + CSS3 + Vanilla JavaScript                        |
| **Database**      | PostgreSQL 16                                            |
| **Communication** | REST API + WebSocket                                     |
| **Hardware**      | ESP32 + Flame + Gas + Water Level + PIR                  |
| **License**       | MIT                                                      |

---

# 📖 Overview

**SCS-RG (Smart Campus Safety & Response Grid)** is an intelligent multi-hazard monitoring and emergency response platform designed for university campuses.

The system continuously monitors multiple laboratories using ESP32 sensor nodes and provides a centralized live dashboard for security personnel.

Instead of monitoring every laboratory independently, SCS-RG computes a unified **Risk Score (0–100)** for every zone, ranks emergencies based on severity, and enables faster emergency response.

---

# 🔥 Supported Hazards

* 🔥 Fire Detection
* ☠️ Gas Leakage Detection
* 🌊 Water Leakage / Flood Detection
* 👤 Human Occupancy Detection

---

# ✨ Features

* ✅ Multi-Zone Monitoring
* ✅ Live Sensor Data
* ✅ Server-side Risk Score Calculation
* ✅ FastAPI REST API
* ✅ WebSocket Live Dashboard
* ✅ PostgreSQL Database
* ✅ Incident History
* ✅ Priority Queue
* ✅ Staff/Admin RBAC
* ✅ Wokwi Simulation Support

---

# 🛠 Technology Stack

| Layer           | Technology                |
| --------------- | ------------------------- |
| Backend         | FastAPI                   |
| Language        | Python 3.10+              |
| ORM             | SQLAlchemy                |
| Validation      | Pydantic                  |
| Database        | PostgreSQL                |
| Driver          | asyncpg                   |
| Frontend        | HTML5                     |
| Styling         | CSS3                      |
| Client          | Vanilla JavaScript        |
| Communication   | REST API + WebSocket      |
| Hardware        | ESP32                     |
| Simulation      | Wokwi                     |
| Tunnel          | Cloudflare Tunnel         |
| Version Control | Git & GitHub              |

---

# 📂 Project Structure

```text
SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid/

│
├── backend/
│   │
│   ├── __pycache__/
│   ├── crud.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── requirements.txt
│   ├── risk_engine.py
│   ├── schemas.py
│   ├── websocket_manager.py
│   └── .env
│
├── frontend/
│   │
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── simulation/
│   │
│   ├── diagram.json
│   ├── sketch.ino
│   └── libraries.txt
│
├── README.md
├── LICENSE
└── .gitignore
```

---

# ⚙️ Prerequisites

Install the following software before running the project.

* Python 3.10+
* Git
* Docker Desktop
* VS Code
* PostgreSQL (Docker)
* Modern Browser

---

# 🚀 Installation

## Clone Repository

```bash
git clone https://github.com/<your-username>/SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid.git

cd SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid
```

---

## Create Virtual Environment

### Windows

```bash
python -m venv venv

venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## Install Dependencies

```bash
cd backend

pip install -r requirements.txt
```

---

# 🐳 PostgreSQL Setup

## Pull PostgreSQL

```bash
docker pull postgres:16-alpine
```

---

## Run PostgreSQL

```bash
docker run -d ^
-p 5432:5432 ^
-e POSTGRES_PASSWORD=postgres ^
-v postgres_data:/var/lib/postgresql/data ^
--name postgres_db ^
postgres:16-alpine
```

Linux/macOS

```bash
docker run -d \
-p 5432:5432 \
-e POSTGRES_PASSWORD=postgres \
-v postgres_data:/var/lib/postgresql/data \
--name postgres_db \
postgres:16-alpine
```

---

## Verify

```bash
docker ps
```

---

# 🔐 Environment Variables

Create a `.env` file inside the **backend** folder.

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/postgres
```

---

# ▶️ Run Backend

```bash
cd backend

uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at

```
http://localhost:8000
```

Swagger Documentation

```
http://localhost:8000/docs
```

---

# 🌐 Run Frontend

Open the **frontend** folder.

```
frontend/
```

Run

```
index.html
```

or

Use **VS Code Live Server**.

---

# 👨‍💻 For Users Who Already Have Docker & PostgreSQL Installed

If Docker Desktop and PostgreSQL are already configured on your computer, follow only these steps.

### Step 1

Clone the repository.

```bash
git clone https://github.com/<your-username>/SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid.git
```

### Step 2

Install Python packages.

```bash
cd backend

pip install -r requirements.txt
```

### Step 3

Make sure PostgreSQL container is running.

```bash
docker ps
```

If stopped,

```bash
docker start postgres_db
```

### Step 4

Run the backend.

```bash
uvicorn main:app --reload
```

### Step 5

Open

```
frontend/index.html
```

Everything should now be working.

---

# 📡 Wokwi Simulation

Run Cloudflare Tunnel

```bash
cloudflared tunnel --url http://localhost:8000
```

Update

```cpp
const char* serverUrl =
"https://your-url.trycloudflare.com/api/v1/ingest";
```

Open the **simulation** folder in Wokwi.

Run the project.

---

# 📡 REST API

| Method | Endpoint                             | Description            |
| ------ | ------------------------------------ | ---------------------- |
| POST   | `/api/v1/ingest`                     | Upload sensor readings |
| GET    | `/api/v1/zones/status`               | Current zone status    |
| GET    | `/api/v1/incidents`                  | Incident history       |
| POST   | `/api/v1/incidents/{id}/acknowledge` | Acknowledge incident   |
| POST   | `/api/v1/admin/override`             | Admin override         |
| WS     | `/ws/dashboard`                      | Live Dashboard         |

---

# 🧠 Risk Formula

```
Risk Score

= 40 × Fire

+ 25 × Gas

+ 20 × Water

+ 15 × Occupancy
```

---

# 🚨 Risk Classification

| Score    | Status   |
| -------- | -------- |
| 0 – 29   | SAFE     |
| 30 – 64  | WARNING  |
| 65 – 100 | CRITICAL |

---

# 🚑 Priority Rules

Priority is calculated using

1. Highest Risk Score

2. Occupancy

3. Earliest Critical Timestamp

---

# 📊 Dashboard

The frontend dashboard provides

* Live Zone Cards
* Sensor Values
* Risk Score
* Zone State
* Priority Queue
* Incident History
* WebSocket Status
* Staff/Admin Controls

---

# 🔒 Security

* API Key Authentication
* Role-Based Access Control
* Server-side Validation
* SQLAlchemy ORM Protection
* Async Database Transactions
* Backend Risk Calculation

---

# 🛠 Troubleshooting

| Problem                | Solution                   |
| ---------------------- | -------------------------- |
| asyncpg missing        | `pip install asyncpg`      |
| PostgreSQL not running | `docker start postgres_db` |
| Dashboard disconnected | Start backend              |
| HTTP Error -1          | Restart Cloudflare Tunnel  |
| Database error         | Verify DATABASE_URL        |
| Wokwi WiFi error       | Use **Wokwi-GUEST**        |

---

# 🚀 Future Improvements

* AI Hazard Prediction
* SMS Alerts
* Email Notifications
* Telegram Bot
* Mobile Application
* MQTT Support
* Thermal Camera
* GIS Campus Mapping

---

# 👨‍💻 Authors

**Project:** SCS-RG (Smart Campus Safety & Response Grid)

**Repository:** SCS-RG-Multi-Hazard-Smart-Campus-Safety-Response-Grid

**Team:** *Team_zero*

**Event:** RoboFusion 1.0 Techathon

**University:** University of Frontier Technology Bangladesh (UFTB)

---

# 📄 License

This project is licensed under the MIT License.

---

# ⭐ Support

If you found this project useful, consider giving it a ⭐ on GitHub.

Good luck at **RoboFusion 1.0 Techathon** 🚀
