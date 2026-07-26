# 🚨 SCS-RG: Multi-Hazard Smart Campus Safety & Response Grid

> **RoboFusion 1.0 Techathon Project**
> Intelligent Campus Hazard Monitoring, Risk Assessment & Emergency Response Platform

---

# 📌 Project Information

| Field            | Value                                                    |
| ---------------- | -------------------------------------------------------- |
| **Project Name** | SCS-RG (Smart Campus Safety & Response Grid)             |
| **Team Name**    | *Your Team Name*                                         |
| **Event**        | RoboFusion 1.0 Techathon                                 |
| **Track**        | Track A (Physical Hardware) / Track B (Wokwi Simulation) |
| **Technology**   | FastAPI + PostgreSQL + ESP32 + WebSocket                 |
| **License**      | MIT                                                      |

---

# 📖 Overview

Modern university campuses contain multiple specialized laboratories such as:

* IoT Lab
* Robotics Lab
* Server Room
* Data Science Lab
* Software Engineering Lab

These laboratories are exposed to multiple hazards:

* 🔥 Fire
* ☠️ Gas Leakage
* 🌊 Water Leakage / Flood
* 👤 Human Occupancy

Most campuses monitor these hazards independently, making it difficult for security teams to identify **which location requires immediate attention during simultaneous emergencies.**

---

## SCS-RG solves this problem by

* Monitoring multiple campus zones simultaneously
* Collecting sensor readings in real time
* Computing an intelligent **Risk Score (0–100)**
* Prioritizing dangerous zones automatically
* Providing a live dashboard for campus security
* Sending instant updates through WebSockets
* Maintaining historical incident records

---

# 🎯 Features

## Multi-Zone Monitoring

Supports unlimited zones.

Example:

* IoT Lab
* Robotics Lab
* Server Room
* Data Science Lab
* Software Lab

---

## Hazard Detection

Each zone continuously monitors:

* 🔥 Flame Sensor
* ☠️ Gas Sensor
* 🌊 Water Level Sensor
* 👤 PIR Occupancy Sensor

---

## Smart Risk Engine

Risk score is calculated **only on the backend**.

ESP32 never decides the emergency level.

Benefits:

* Secure
* Reliable
* Tamper resistant

---

## Live Dashboard

Real-time dashboard displays

* Zone Status
* Sensor Values
* Risk Score
* Current Priority
* Incident History
* Acknowledgement Status

No manual page refresh required.

---

## Priority Queue

When multiple zones become critical simultaneously, the system automatically ranks them.

Example

| Priority | Zone         | Risk |
| -------- | ------------ | ---- |
| #1       | Server Room  | 94   |
| #2       | IoT Lab      | 89   |
| #3       | Robotics Lab | 73   |

---

## Incident Management

Security staff can

* Acknowledge incidents
* View history
* Track response time
* Review previous emergencies

---

## Role-Based Access Control (RBAC)

### Staff

* View dashboard
* View incidents
* Acknowledge alerts

### Admin

Everything Staff can do plus

* Override emergencies
* Manage users
* Manage zones

---

# 🏗 System Architecture

```text
                    +----------------------+
                    |    ESP32 Node 1      |
                    |  IoT Laboratory      |
                    +----------+-----------+
                               |
                    HTTP POST (/ingest)
                               |
+------------------------------v------------------------------+
|                     FastAPI Backend                         |
|-------------------------------------------------------------|
| Authentication                                               |
| Validation                                                   |
| Risk Engine                                                  |
| Database                                                     |
| Incident Manager                                             |
| WebSocket Server                                              |
+-------------+-----------------------------+-----------------+
              |                             |
              |                             |
      PostgreSQL Database            WebSocket Updates
              |                             |
              |                             |
     +--------v---------+         +---------v---------+
     | Incident Storage |         | Live Dashboard    |
     +------------------+         +-------------------+
```

---

# 🛠 Technology Stack

| Layer            | Technology                |
| ---------------- | ------------------------- |
| Backend          | FastAPI                   |
| Language         | Python 3.10+              |
| ORM              | SQLAlchemy Async          |
| Database         | PostgreSQL 16             |
| Driver           | asyncpg                   |
| Frontend         | HTML + CSS + JavaScript   |
| Communication    | REST API + WebSocket      |
| Hardware         | ESP32                     |
| Simulation       | Wokwi                     |
| Tunneling        | Cloudflare Tunnel / ngrok |
| Containerization | Docker                    |

---

# 📂 Project Structure

```text
scs-rg/

│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── risk_engine.py
│   ├── websocket_manager.py
│   ├── dependencies.py
│   └── auth.py
│
├── frontend/
│   └── index.html
│
├── requirements.txt
├── .env
├── README.md
└── docker-compose.yml
```

---

# ⚙ Prerequisites

Install the following software.

* Git
* Python 3.10+
* Docker Desktop
* PostgreSQL (Docker)
* VS Code
* Modern Browser

---

# 🚀 Installation Guide

## 1. Clone Repository

```bash
git clone https://github.com/yourusername/scs-rg.git

cd scs-rg
```

---

## 2. Create Virtual Environment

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

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Example requirements

```text
fastapi
uvicorn[standard]
sqlalchemy
asyncpg
pydantic
python-dotenv
```

---

# 🐳 PostgreSQL Setup

Pull image

```bash
docker pull postgres:16-alpine
```

Run container

```bash
docker run -d \
-p 5432:5432 \
-e POSTGRES_PASSWORD=postgres \
-v postgres_data:/var/lib/postgresql/data \
--name postgres_db \
postgres:16-alpine
```

Verify

```bash
docker ps
```

---

# 🔐 Environment Variables

Create `.env`

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/postgres
```

---

# ▶ Run Backend

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Swagger

```
http://localhost:8000/docs
```

---

# 🌐 Run Frontend

Navigate to

```text
frontend/
```

Open

```
index.html
```

or

Use **Live Server** in VS Code.

---

# 📡 Wokwi Simulation

## Step 1

Run Cloudflare Tunnel

```bash
cloudflared tunnel --url http://localhost:8000
```

Example

```
https://abc.trycloudflare.com
```

---

## Step 2

Update ESP32

```cpp
const char* serverUrl =
"https://abc.trycloudflare.com/api/v1/ingest";
```

---

## Step 3

Run Simulation

Expected Serial Output

```text
WiFi Connected

Sending sensor data...

Response OK
```

---

# 🔌 Physical Hardware

Supported Hardware

* ESP32
* Flame Sensor
* MQ Gas Sensor
* Water Level Sensor
* PIR Sensor

Each ESP32 represents one zone.

---

# 📡 REST API

## POST

```
/api/v1/ingest
```

Uploads sensor readings.

Headers

```
X-API-Key
```

Example

```json
{
  "zone_id":"iot_lab",
  "fire":1,
  "gas":450,
  "water":0,
  "pir":1
}
```

Response

```json
{
  "status":"ok",
  "state":"CRITICAL",
  "risk":83.5
}
```

---

## GET

```
/api/v1/zones/status
```

Returns all zones.

---

## GET

```
/api/v1/incidents
```

Returns incident history.

---

## POST

```
/api/v1/incidents/{id}/acknowledge
```

Acknowledges incident.

---

## POST

```
/api/v1/admin/override
```

Manual admin override.

---

## WebSocket

```
/ws/dashboard
```

Real-time updates.

---

# 🗄 Database Design

Main Tables

```text
users

zones

readings

incidents

acknowledgments
```

Relationships

```
zones
   |
   +------ readings

zones
   |
   +------ incidents

incidents
      |
      +------ acknowledgments

users
      |
      +------ acknowledgments
```

---

# 🧠 Risk Engine

The backend computes the risk score.

```
Risk =
40 × Fire
+
25 × Gas
+
20 × Water
+
15 × Occupancy
```

Weights

| Parameter | Weight |
| --------- | ------ |
| Fire      | 40     |
| Gas       | 25     |
| Water     | 20     |
| Occupancy | 15     |

Maximum Score

```
100
```

---

# 🚨 Classification

| Risk   | State    |
| ------ | -------- |
| 0–29   | SAFE     |
| 30–64  | WARNING  |
| 65–100 | CRITICAL |

---

# 🚑 Priority Algorithm

When multiple critical zones exist

Priority is determined by

1. Highest Risk Score
2. Occupied Zone (PIR)
3. Earliest Critical Time

Example

| Priority | Zone         | Risk |
| -------- | ------------ | ---- |
| 1        | Server Room  | 96   |
| 2        | IoT Lab      | 90   |
| 3        | Robotics Lab | 71   |

---

# 📈 Dashboard Features

* Live WebSocket updates
* Risk score visualization
* Incident notifications
* Priority ranking
* Historical events
* Acknowledge button
* Admin override
* Online / Offline zone status

---

# 🔒 Security

* API Key authentication
* Role-Based Access Control
* Backend validation
* Server-side risk computation
* SQLAlchemy ORM protection
* Async database transactions

---

# 🧪 Testing

## Backend

Visit

```
http://localhost:8000/docs
```

Test every endpoint.

---

## Frontend

Verify

```
🟢 Live
```

appears.

---

## ESP32

Expected

```
WiFi Connected

Sending data...

Response OK
```

---

# 🛠 Troubleshooting

| Problem                | Solution                             |
| ---------------------- | ------------------------------------ |
| asyncpg missing        | `pip install asyncpg`                |
| Docker port busy       | Stop existing PostgreSQL container   |
| Dashboard disconnected | Ensure backend is running            |
| HTTP Error -1          | Restart Cloudflare Tunnel            |
| Validation error       | Map sensor values to expected ranges |
| Database missing       | Recreate tables or run migrations    |
| Wokwi WiFi issue       | Use `Wokwi-GUEST` SSID               |

---

# 📌 Future Improvements

* SMS Alerts
* Email Notifications
* Telegram Bot
* AI Fire Prediction
* Thermal Camera Integration
* MQTT Support
* Edge AI
* Mobile Application
* GIS Campus Map
* Emergency Route Planning

---

# 👨‍💻 Authors

**Team:** *Your Team Name*

**Event:** RoboFusion 1.0 Techathon

**University:** University of Frontier Technology Bangladesh (UFTB)

---

# ⭐ If you like this project

Give this repository a ⭐ on GitHub and support future development.

---

## 📄 License

This project is released under the **MIT License**.
