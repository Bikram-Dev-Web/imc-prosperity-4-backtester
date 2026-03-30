# 🧠 IMC Prosperity 3 Backtester Setup Guide

This repository contains our trading strategy and analysis for the IMC Prosperity 3 competition.

---

## 🚀 Quick Start (2–3 minutes)

### 1️⃣ Clone the repository

```bash
git clone <your-repo-link>
cd imc-prosperity-3-backtester
```

---

### 2️⃣ Create a virtual environment

```bash
python -m venv .venv
```

---

### 3️⃣ Activate the virtual environment

#### On Windows:

```bash
.venv\Scripts\activate
```

#### On Mac/Linux:

```bash
source .venv/bin/activate
```

---

### 4️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

### 5️⃣ Run the backtester

```bash
python -m prosperity3bt trader.py 0
```

---

## 📊 Running the Notebook (Optional)

If you want to explore data:

```bash
jupyter notebook
```

Then open:

```
research.ipynb
```

⚠️ Make sure to select the `.venv` kernel in VS Code / Jupyter.

---

## 📁 Project Structure

```
imc-prosperity-3-backtester/
│
├── trader.py              # Main trading logic
├── research.ipynb        # Data analysis notebook
├── requirements.txt      # Dependencies
│
├── prosperity3bt/        # Backtester engine
│   ├── datamodel.py
│   ├── runner.py
│   └── ...
│
└── custom_data/          # Market data
```

---

## ⚠️ Important Notes

* Do NOT use global Python — always activate `.venv`
* Do NOT modify files inside `prosperity3bt/`
* Make sure imports in `trader.py` are correct:

```python
from prosperity3bt.datamodel import *
```

---

## 🛠 Common Issues

### ❌ Module not found

👉 Fix:

```bash
pip install -r requirements.txt
```

---

### ❌ Wrong Python environment

👉 Fix:
Make sure `.venv` is activated OR run:

```bash
.venv\Scripts\python -m prosperity3bt trader.py 0
```

---

## 🎯 Goal

* Analyze price data 📈
* Build trading strategies 🤖
* Optimize profit 💰

---

## 👨‍💻 Contributors

* Your Name
* Teammate Name

---

## 🔥 Pro Tip

Always run installs using:

```bash
python -m pip install <package>
```

This avoids environment issues.

---

Happy trading 🚀
