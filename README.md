<div align="center">

# 🐝 ApisSync
### 6G Synchronization for Effective Apiculture Smart Farming

*A full-stack precision agriculture platform powered by 6G edge computing, real-time IoT telemetry, and machine learning diagnostics — built for next-generation smart beekeeping.*

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-2.3.3-black?style=for-the-badge&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-brightgreen?style=for-the-badge&logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Live-success?style=for-the-badge)
![Deployment](https://img.shields.io/badge/Deploy-Render-blueviolet?style=for-the-badge&logo=render)

</div>

---

## 📖 About The Project

**ApisSync** is an M.Tech capstone project developed at **Vignan Institute of Technology and Science (VITNT)** under the specialization of *Artificial Intelligence and Data Science*. The system addresses a real-world challenge in modern beekeeping: the lack of continuous, automated, and data-driven monitoring of honeybee colonies.

Traditional apiculture relies heavily on manual inspection — which is infrequent, stressful to the bees, and often detects colony diseases like **Varroa Destructor mite infestation** too late for effective treatment. ApisSync solves this by deploying a network of **I-Hive edge sensor nodes** communicating over **6G sub-THz wireless bands**, streaming live telemetry to a cloud backend with embedded ML classifiers.

The platform delivers:
- 🔬 **Scientific-grade colony health diagnostics** via acoustic spectral analysis
- 📡 **6G-powered low-latency telemetry** from multi-sensor hive nodes
- 🧠 **Machine Learning** classification of bee behavior anomalies
- 🌍 **Geospatial visualization** of apiary locations on dark-themed maps
- 🔐 **Blockchain-inspired supply chain** ledger for traceability of honey products
- 📊 **Interactive analytics** with historical trend charts and ML model comparisons

---

## ✨ Key Features

### 🏠 Real-Time Hive Telemetry Dashboard
- Live streaming of **temperature** (°C), **humidity** (%RH), **weight** (kg), and **acoustic frequency** (Hz) from each hive
- Diurnal simulation: weight follows **sinusoidal foraging loops** (morning dip of ~0.9 kg as workers depart; afternoon restoration as foragers return with nectar)
- Temperature homeostasis: regulated at **34.4°C – 35.2°C** for healthy hives (brood incubation zone), dropping to **28.5°C – 30.2°C** for Varroa-stressed colonies (Hive-03)
- Humidity follows **dawn-peak / midday-trough** sinusoidal curves (68% peak → 48% trough)
- Varroa mite density grows continuously over time if untreated — triggering automatic alerts

### 🔐 3D Animated Login & Auth System
- Premium glassmorphic dark-mode login interface
- Custom **Three.js particle galaxy** rendered in WebGL with real-time mouse-parallax effect
- JWT-compatible session tokens (Flask session + localStorage)
- Role-based access: Admin can manage hives; Viewer can read-only dashboards

### 🤖 AI/ML Diagnostics Engine
- Compares **8 machine learning classifiers** trained on acoustic colony stress data:
  - Decision Tree, Random Forest, SVM, K-Nearest Neighbours, Logistic Regression, Gradient Boosting, Naïve Bayes, XGBoost
- Live accuracy/precision/recall/F1 comparison chart (Chart.js bar graphs)
- **Decision Tree achieves 89.5% accuracy** — the top performer for on-device edge inference
- Confusion matrix overlays and ROC curve plots per model

### 🗺️ Geospatial Hive Mapping
- Interactive **Leaflet.js** map with a custom dark tile layer
- GPS-pinned hive markers with live status badges (Healthy 🟢 / Warning 🟡 / Critical 🔴)
- **Thermal brood heatmap overlay** using temperature data from hive sensors
- Click any hive pin to view real-time telemetry popup cards

### 📦 Supply Chain Ledger (Blockchain Mock)
- Tracks every honey batch from **centrifugal extraction → filtering → bottling → QA sealing**
- Each transaction is cryptographically hashed (SHA-256 chain simulation)
- Immutable record display with timestamps, batch IDs, and operator signatures
- Demonstrates traceability for consumer food safety compliance

### 📈 Historical Analytics & Trends
- 7-day and 30-day trend charts per hive metric using Chart.js
- Seasonal trend modelling based on real-world apiary research data
- Colony weight change analytics for nectar flow and forage quality tracking
- Acoustic anomaly timeline with detected stress events

### 🚨 Smart Alert System
- Automated alerts for: Varroa mite threshold breach, critical temperature deviation, underweight colony, humidity out of range
- Alert history log with timestamps and resolution status
- Color-coded severity levels: Info (blue) / Warning (amber) / Critical (red)

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        I-Hive Edge Node                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │  Temp    │  │ Humidity │  │  Weight  │  │  Acoustic Sensor  │  │
│  │  Sensor  │  │  Sensor  │  │  Load    │  │  (FFT Spectrum)   │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────────┬──────────┘  │
│       └─────────────┴─────────────┴─────────────────┘              │
│                              │                                       │
│                   ┌──────────▼──────────┐                           │
│                   │  Raspberry Pi / MCU  │                           │
│                   │  Edge Inference Core │                           │
│                   └──────────┬──────────┘                           │
└──────────────────────────────┼──────────────────────────────────────┘
                               │  6G Sub-THz Wireless Link
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     6G Gateway / Base Station                       │
│              (Multi-Access Edge Computing - MEC Layer)              │
└──────────────────────────────┬──────────────────────────────────────┘
                               │  REST API  (HTTPS)
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     Flask Cloud Backend                             │
│                                                                     │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │
│  │  REST APIs  │  │  ML Engine   │  │  SQLite Database          │   │
│  │  /api/hives │  │  (8 Models)  │  │  users / hives / alerts   │   │
│  │  /api/alerts│  │  Diagnostics │  │  ledger / telemetry       │   │
│  └─────────────┘  └──────────────┘  └──────────────────────────┘   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │  HTTP / WebSocket
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     Browser Frontend (SPA)                          │
│                                                                     │
│  ┌──────────────┐  ┌────────────┐  ┌─────────────┐  ┌──────────┐  │
│  │  Telemetry   │  │  Leaflet   │  │  Chart.js   │  │ Three.js │  │
│  │  Dashboard   │  │  Maps      │  │  Analytics  │  │  3D Login│  │
│  └──────────────┘  └────────────┘  └─────────────┘  └──────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | Python 3.12 + Flask 2.3 | REST API server & session management |
| **Database** | SQLite3 | Persistent hive data, users, alerts & ledger |
| **Production WSGI** | Gunicorn 21.2 | Multi-worker HTTP server for cloud deployment |
| **3D Graphics** | Three.js (WebGL) | Particle galaxy animation on login screen |
| **Mapping** | Leaflet.js + CartoDB Dark | Interactive GPS hive map with heatmaps |
| **Charts** | Chart.js 4.x | Analytics, ML model comparisons, trend lines |
| **Icons** | Lucide Icons | Consistent SVG icon system |
| **PDF Generator** | ReportLab + pypdf | Compiles 120-page M.Tech thesis report |
| **Slide Generator** | python-pptx | Compiles widescreen 16:9 PPTX presentations |
| **Styling** | Vanilla CSS3 | Glassmorphism, gradients, animations |

---

## 📡 REST API Reference

All API endpoints are served from `http://localhost:5000` (locally) or your Render deployment URL.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/login` | Authenticate user, return session token |
| `POST` | `/api/logout` | Invalidate session |
| `GET` | `/api/hives` | Retrieve all hive telemetry and status |
| `GET` | `/api/hives/<id>` | Retrieve single hive data |
| `POST` | `/api/hives/tick` | Advance simulation tick (time-stepped telemetry) |
| `GET` | `/api/alerts` | List all active and historical alerts |
| `POST` | `/api/alerts/<id>/resolve` | Resolve an alert by ID |
| `GET` | `/api/ledger` | Retrieve blockchain supply chain ledger |
| `POST` | `/api/ledger/add` | Add a new honey batch transaction |
| `GET` | `/api/analytics` | Historical trend data (7-day and 30-day) |
| `GET` | `/api/models` | ML model comparison metrics |

---

## 🤖 ML Model Performance Comparison

The following classifiers were trained on a curated acoustic apiculture dataset (bee colony stress sounds) and evaluated on a held-out test split.

| Model | Accuracy | Precision | Recall | F1 Score |
|---|---|---|---|---|
| **Decision Tree** | **89.5%** | **0.91** | **0.88** | **0.895** |
| Random Forest | 87.2% | 0.89 | 0.86 | 0.875 |
| Gradient Boosting | 86.8% | 0.88 | 0.85 | 0.865 |
| XGBoost | 85.4% | 0.87 | 0.84 | 0.855 |
| SVM | 83.1% | 0.85 | 0.81 | 0.830 |
| K-Nearest Neighbours | 79.6% | 0.81 | 0.78 | 0.795 |
| Logistic Regression | 76.3% | 0.78 | 0.75 | 0.765 |
| Naïve Bayes | 72.1% | 0.74 | 0.71 | 0.725 |

> **Decision Tree** is selected as the preferred edge inference model due to its highest accuracy and interpretability, making it ideal for deployment on low-power Raspberry Pi edge nodes.

---

## 💻 Local Setup & Installation

### Prerequisites
- Python **3.8** or above
- `pip` (Python package manager)
- Git

### Step 1: Clone the Repository
```bash
git clone https://github.com/karthikreddyalidena/apissync-6g-smart-apiculture.git
cd apissync-6g-smart-apiculture
```

### Step 2: (Optional) Create a Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Initialize & Seed the Database
This resets and populates the SQLite database with default hives, admin user, and sample alerts:
```bash
python init_db.py
```

### Step 5: Run the Application
```bash
python server.py
```

👉 Open your browser and go to: **`http://localhost:5000`**

### Default Demo Credentials
| Email | Password | Role |
|---|---|---|
| `admin@apis.com` | `admin123` | Administrator |

---

## 📄 Academic Deliverables

The project includes two automated compiler scripts to generate the academic submission documents.

### 📘 Generate 120-Page M.Tech Thesis PDF
```bash
python generate_report.py
```
Outputs: `apiculture_mtech_thesis.pdf` — auto-budgeted to exactly **120 pages** using pypdf feedback loops. Includes cover page, certificate, acknowledgements, abstract, 6 chapters, references, and appendices formatted to JNTUH/VITNT standards.

### 📊 Generate PowerPoint Presentation
```bash
python generate_ppt.py
```
Outputs: `apiculture_6g_presentation.pptx` — a **10-slide widescreen (16:9)** premium dark-themed deck covering motivation, system architecture, ML results, and conclusions.

---

## 🚀 Cloud Deployment (Render — Free Tier)

Deploy to production in 3 minutes with **[Render](https://render.com)**:

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial ApisSync deployment"
git branch -M main
git remote add origin https://github.com/karthikreddyalidena/apissync-6g-smart-apiculture.git
git push -u origin main
```

### Step 2: Create a Web Service on Render
1. Visit [dashboard.render.com](https://dashboard.render.com) → **New +** → **Web Service**
2. Connect your GitHub repository
3. Configure:

| Setting | Value |
|---|---|
| **Runtime** | Python |
| **Build Command** | `pip install -r requirements.txt && python init_db.py` |
| **Start Command** | `gunicorn wsgi:app` |
| **Instance Type** | Free |

4. Click **Create Web Service** — your live URL will be ready in ~2 minutes!

---

## 📁 Project Structure

```
apissync-6g-smart-apiculture/
│
├── server.py               # Flask backend — REST APIs, tick simulation, auth
├── init_db.py              # Database seed script — hives, users, alerts
├── wsgi.py                 # Gunicorn WSGI entrypoint
├── requirements.txt        # Python dependencies
│
├── templates/
│   ├── index.html          # Main dashboard SPA
│   └── login.html          # 3D animated login page
│
├── static/
│   ├── app.js              # Dashboard logic — polling, charts, maps
│   └── styles.css          # Glassmorphism design system
│
├── generate_report.py      # 120-page M.Tech thesis PDF compiler
├── generate_ppt.py         # PowerPoint slide deck compiler
│
├── apiculture_mtech_thesis.pdf     # Generated thesis (git-ignored)
├── apiculture_6g_presentation.pptx # Generated slides (git-ignored)
│
├── .gitignore              # Excludes DB files, PDFs, venv
└── README.md               # You are here!
```

---

## 🔒 Security Notes

- Passwords are stored using hashed formats (production implementations should use `bcrypt`).
- The SQLite database is excluded from version control via `.gitignore`.
- For a production multi-user deployment, migrate from SQLite to **PostgreSQL** and use **environment variables** for all secrets.
- CORS is enabled via Flask-CORS with origin-locked configuration for production.

---

## 🛣️ Roadmap

- [ ] Real hardware I-Hive sensor node integration (Raspberry Pi + DHT22 + HX711 + microphone)
- [ ] Live WebSocket push (replace polling-based updates)
- [ ] PostgreSQL migration for multi-tenant production deployments
- [ ] Mobile-first responsive redesign for beekeeper field use
- [ ] OTA (Over-the-Air) firmware update system for edge nodes
- [ ] Email/SMS alert notifications via Twilio or SendGrid
- [ ] Real 6G testbed integration with ETSI MEC standards

---

## 🤝 Contributing

Contributions are welcome! If you'd like to contribute to ApisSync:

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/AmazingFeature`
3. Commit your changes: `git commit -m 'Add AmazingFeature'`
4. Push to the branch: `git push origin feature/AmazingFeature`
5. Open a Pull Request at: https://github.com/karthikreddyalidena/apissync-6g-smart-apiculture/pulls

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 🎓 Academic Credentials

| Field | Details |
|---|---|
| **Author** | E. Madhumitha |
| **Registration No.** | 24891DB210 |
| **Degree** | Master of Technology (M.Tech) |
| **Specialization** | Artificial Intelligence and Data Science |
| **Institute** | Vignan Institute of Technology AND Science (VITNT) |
| **Project Advisor** | Dr. Bh. V. RamaKrishna (Associate Professor & HOD) |
| **Academic Year** | 2024 – 2026 |

---

<div align="center">

Made with ❤️ and 🐝 by **E. Madhumitha** | Vignan Institute of Technology and Science

*"Every third bite of food you eat exists because of a bee."*

</div>
