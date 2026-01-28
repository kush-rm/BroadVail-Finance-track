# ▶️ RUN INSTRUCTIONS

## Quick Start (Copy & Paste)

### 1️⃣ Install Everything
```bash
pip install -r requirements.txt
cd frontend && npm install && cd ..
```

### 2️⃣ Train Models (First Time)
```bash
python train_models.py
```

### 3️⃣ Start Backend (Terminal 1)
```bash
cd backend
python app.py
```

### 4️⃣ Start Frontend (Terminal 2 - New Terminal)
```bash
cd frontend
npm start
```

### 5️⃣ Open Browser
Go to: **http://localhost:3000**

---

## ✅ Check if Everything Works

```bash
# Check Python packages
python -c "import flask, pandas, xgboost; print('✅ Python packages OK')"

# Check Node
node --version

# Check if models exist
ls models/*.pkl
```

---

## 🎯 What Should Happen

**Backend (Terminal 1):**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

**Frontend (Terminal 2):**
```
Compiled successfully!
webpack compiled successfully
```

**Browser:**
- Beautiful apartment-themed dashboard loads
- Navigation bar at top
- Overview page with metrics

---

## ⚠️ Common Issues

**"Module not found"**
→ Run: `pip install -r requirements.txt`

**"npm: command not found"**
→ Install Node.js from nodejs.org

**"Port 5000 already in use"**
→ Kill the process or change port in `backend/app.py`

**"Models not found"**
→ Run: `python train_models.py`

---

## 🎉 Success!

If you see the dashboard at http://localhost:3000, you're all set! 🚀

