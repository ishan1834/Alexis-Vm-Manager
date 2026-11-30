# ⚡ ALEXIS — Alexis Memory Lab + PY-DOS VM Manager

<div align="center">

### 🖥️ Operating Systems Lab Project

**A memory-management simulator integrated with a simulated virtual-machine manager.**

</div>

---

## 👨‍💻 Project & Student Details

| Detail | Information |
|---|---|
| **Student Name** | Ishan Jha |
| **Roll Number** | 2401010022 |
| **Course** | Operating System Lab |
| **Instructor** | Dr. Sneha Lata Yadav |
| **Project** | ALEXIS — Alexis Memory Lab + PY-DOS VM Manager |

---

## 🚀 Getting Started

Follow these steps to run ALEXIS locally.

### 1. Extract the project

Extract the ZIP archive to your preferred directory.

### 2. Open PowerShell

Open PowerShell in the extracted `ALEXIS_Merged` project folder.

### 3. Create and activate a virtual environment *(recommended)*

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Launch ALEXIS

```powershell
streamlit run app.py
```

### 5. Launch the PY-DOS VM Manager

- Open ALEXIS in your browser.
- Select **PY-DOS VM Manager** from the sidebar.
- Create and configure a simulated VM.
- Press **Launch** to open its PY-DOS window.

---

## 🧩 Integrated Components

- 🧠 **Alexis Memory Lab:** Original Streamlit-based memory-management simulator and core modules.
- 🖥️ **PY-DOS VM Engine:** Integrated VM engine, configuration, and virtual disk files.
- ⚙️ **VM Manager Interface:** Create, list, launch, and delete simulated virtual machines from within ALEXIS.
- 📁 **VM Storage:** VM configuration and virtual disk files stored under `pydos/vms/`.
- 📜 **Event Log:** Existing Alexis event-log display adapted to handle mixed entry formats.

---

## 🛠️ Technology & Environment

| Component | Details |
|---|---|
| Interface | Streamlit |
| Runtime | Python |
| VM Window | Tkinter desktop window |
| Environment | Python virtual environment (`.venv`) |
| VM Data | `pydos/vms/` |

---

## ⚠️ Important Notes

> **PY-DOS virtual machines are simulated environments, not hardware-virtualized machines.**

- RAM and disk configuration values are simulation settings; they do not reserve actual host resources.
- Launching a VM window requires Python and a desktop session with **Tkinter** available.
- This integration represents an initial merge of the Alexis memory allocator and PY-DOS VM manager.
- Alexis's memory allocator and each PY-DOS VM's simulated RAM are **not yet unified into one shared allocation engine**.

---

<div align="center">

### ⚡ ALEXIS

*Exploring memory management, virtual machines, and operating-system concepts through simulation.*

**Operating System Lab · Ishan Jha · 2401010022**

</div>
