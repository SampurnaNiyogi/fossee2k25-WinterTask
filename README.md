# 🏭 Chemical Plant Equipment Monitor

**A comprehensive full-stack solution for visualizing and analyzing industrial equipment telemetry.**

This project implements a three-tier architecture to monitor critical parameters—**Flowrate**, **Pressure**, and **Temperature**—across various chemical processing units. It demonstrates a seamless integration between a Python-based backend, a modern web interface, and a native desktop application.

---

## 🧩 System Architecture

The project is composed of three distinct modules:

1.  **Core Server (API):** Built with **Django & DRF**, serving as the central hub for data parsing, storage (SQLite), and authentication.
2.  **Web Client:** A responsive **React.js** dashboard for accessible remote monitoring via a browser.
3.  **Desktop Station:** A **PyQt5** application for on-premise, native control and visualization.

---

## 📦 Capabilities

| Feature | Description |
| :--- | :--- |
| **Data Ingestion** | Robust CSV parsing engine using *Pandas* to handle bulk equipment data. |
| **Real-time Analytics** | Dynamic *Chart.js* (Web) and *Matplotlib* (Desktop) graphs for immediate trend analysis. |
| **Dual Reporting** | Generate high-fidelity PDFs server-side (*ReportLab*) or capture client-side views. |
| **Secure Logic** | Implementation of *JWT (JSON Web Tokens)* for stateless, secure user authentication. |
| **Adaptive UI** | Integrated Dark/Light themes across all platforms for user comfort. |

---

## 🔌 Getting Started

### 🟢 Part 1: The Backend (Django API)
*This service must be running for clients to connect.*

1.  **Clone and Enter Directory:**
    ```bash
    git clone [https://github.com/Hrichikcoder/fossee2k25-WinterTask](https://github.com/Hrichikcoder/fossee2k25-WinterTask)
    cd backend
    ```

2.  **Environment Setup:**
    *It is highly recommended to use a virtual environment.*
    ```bash
    # Create
    python -m venv env

    # Activate (Windows)
    env\Scripts\activate
    # Activate (Mac/Linux)
    source env/bin/activate
    ```

3.  **Install Python Libraries:**
    ```bash
    pip install django djangorestframework django-cors-headers djangorestframework-simplejwt pandas matplotlib reportlab
    ```

4.  **Database Initialization:**
    ```bash
    cd FOSSEE
    python manage.py migrate
    ```

5.  **Create Superuser (Required for Login):**
    *You need a user account to log in to the app. Run this command and follow the prompts to create one.*
    ```bash
    python manage.py createsuperuser
    ```

6.  **Launch API:**
    ```bash
    python manage.py runserver
    ```
    ✅ *Status: API online at `http://127.0.0.1:8000/`*

---

### 🔵 Part 2: The Web Dashboard (React)

1.  **Navigate to Frontend Source:**
    *Open a new terminal window.*
    ```bash
    cd frontend_web
    ```

2.  **Install JavaScript Dependencies:**
    ```bash
    npm install axios chart.js react-chartjs-2 html2canvas jspdf
    ```

3.  **Launch Development Server:**
    ```bash
    npm start
    ```
    ✅ *Status: Dashboard accessible at `http://localhost:3000/`*

---

### 🟠 Part 3: The Desktop Client (PyQt5)

1.  **Install GUI Requirements:**
    *(Ensure your Python virtual environment is active)*
    ```bash
    pip install PyQt5 requests
    ```

2.  **Execute Application:**
    ```bash
    python main.py
    ```

---

## 📋 Data Input Guidelines

The system strictly validates uploaded CSV files. To ensure successful processing, your data files must adhere to the following schema:

**Required Columns:** `Name`, `Type`, `Flowrate`, `Pressure`, `Temperature`

**Example Content (`data.csv`):**
```csv
Name,Type,Flowrate,Pressure,Temperature
Pump-A,Pump,120.5,5.5,60.2
Valve-01,Valve,0,4.2,25.0
```
## 📝 Usage
Register/Login: Create an account via the API or Django Admin.

Upload: Use the "Upload CSV" button to ingest data.

Analyze: Click on table rows to view specific equipment metrics in the chart.

Report: Click "Download PDF" to generate a summary report.
