# AI-Based Smart Routing in VANETs for Emergency Vehicles

A comprehensive, research-grade, and publication-ready Final Year Project (FYP) and WSN conference-level simulation system. This project models realistic urban traffic flows, wireless V2V/V2I communication protocols (IEEE 802.11p/DSRC), preemptive priority traffic lights, machine learning traffic predictors, and a **Deep Q-Network (DQN) + Hybrid A\*** adaptive priority routing engine.

Everything is visualised in real-time on a high-fidelity, futuristic dark-themed React dashboard.

---

## 🌟 Core System Architecture

The project is structured into three highly modular and scalable components:

```
├── backend/                  # High-Fidelity Python Simulator & ML API
│   ├── simulator.py          # Discrete-event graph simulator & DSRC channel math
│   ├── ai_routing.py         # PyTorch/NumPy Deep Q-Network & Hybrid DQN-A* Router
│   ├── predictor.py          # Scikit-learn congestion forecaster
│   └── main.py               # FastAPI server & real-time WebSockets stream
│
├── frontend/                 # Futuristic React & Tailwind Dashboard
│   ├── src/
│   │   ├── App.jsx           # Live interactive canvas map, telemetry, and graphs
│   │   ├── main.jsx          # Mount coordinator
│   │   └── index.css         # Global cyber styling, scrollbars, and neon glows
│   ├── tailwind.config.js    # Tailwind scanner & custom neon color schemes
│   └── package.json          # Node modules dependencies
│
├── paper/                    # IEEE Publication Material
│   └── ieee_paper.md         # Full publication-ready LaTeX-compatible research paper
│
└── README.md                 # Project launch manual (this file)
```

---

## 🛠️ Tech Stack & Dependencies

### Backend (Python 3.8+):
- **FastAPI** & **Uvicorn** for REST APIs & WebSockets streaming.
- **PyTorch** (for the Deep Q-Network reinforcement learning agent).
- **Scikit-Learn** & **NumPy** for proactive congestion forecasting.

### Frontend:
- **React.js** (Vite-scaffolded).
- **Tailwind CSS v3** for slick cyber component styling.
- **Lucide React** for high-tech vector icons.
- **HTML5 Canvas** (Custom rendering for extremely smooth, high-frequency V2X range rings, V2V line transmissions, and vehicle coordinate rendering).

---

## 🚀 Quick Start Guide

### Step 1: Run the Backend API Service
1. Open your terminal in the **root project directory** (`c:\Users\WAZIR AMMAR HAIDER\Desktop\8Th Semester\WSN\Project`).
2. Install the Python dependencies:
   ```bash
   pip install fastapi uvicorn numpy torch scikit-learn
   ```
3. Run the FastAPI development server from the root directory:
   ```bash
   uvicorn backend.main:app --reload --port 8000
   ```
   *Note: Running uvicorn from the root directory ensures all internal package imports (`from backend.simulator import ...`) are resolved correctly without path issues.*

### Step 2: Run the React Dashboard
1. Navigate to the `frontend/` directory in your terminal.
2. Ensure you have Node.js installed, then install packages:
   ```bash
   npm install
   ```
3. Boot up the Vite dev server:
   ```bash
   npm run dev
   ```
4. Open the displayed URL (normally `http://localhost:5173`) in your web browser.

---

## 🔬 Presentation & Research Highlights

This project includes a fully written, publication-grade academic conference paper structured for standard **IEEE publications**.
- **Location**: Check the compiled paper in `paper/ieee_paper.md`.
- **Mathematical Formulations Included**:
  - **Greenshields Traffic Flow Model**: Models how vehicle velocities drop as density increases.
  - **Log-Distance Wireless Path Loss**: Emulates urban shadowing fading in the 5.9 GHz DSRC spectrum.
  - **Dynamic Packet Delivery Ratio (PDR)**: Models V2V/V2I channel collisions and packet loss based on local node density and distance.
  - **MDP Reinforcement Learning State, Actions, and Rewards**: Formalizes the state-space and negative-cost reward functions for DQN optimization.
  - **Preemptive Intersection Preemption**: Simulates vehicles triggering traffic signals ahead to turn green for prioritizing the ambulance.
  - **Hybrid Cost Formula**: Fuses global A* heuristic search with localized deep Q-values.
