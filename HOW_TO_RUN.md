# 🚀 How to Run the Project

## Step-by-Step Instructions

### Prerequisites
- Python 3.8+ installed
- Node.js and npm installed
- All CSV data files in the project root

### Step 1: Install Dependencies

**Python dependencies:**
```bash
pip install -r requirements.txt
```

**Node.js dependencies:**
```bash
cd frontend
npm install
cd ..
```

### Step 2: Train Models (First Time Only)

```bash
python train_models.py
```

⏱️ This takes 5-15 minutes. You only need to do this once.

### Step 3: Start the Application

You need **2 terminal windows**:

#### Terminal 1: Start Backend
```bash
cd backend
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
```

#### Terminal 2: Start Frontend
```bash
cd frontend
npm start
```

You should see:
```
Compiled successfully!
You can now view broadvail-frontend in the browser.
  Local: http://localhost:3000
```

### Step 4: Open in Browser

Open **http://localhost:3000** in your web browser.

## 🎉 That's It!

Your beautiful apartment-themed dashboard is now running!

## 🔄 Quick Commands

**If models are already trained:**
```bash
# Terminal 1
cd backend && python app.py

# Terminal 2  
cd frontend && npm start
```

**Or use the automated script:**
```bash
./start.sh
```

## 🐛 Troubleshooting

### Backend won't start?
- Check if port 5000 is available
- Make sure models are trained: `python train_models.py`
- Check if Flask is installed: `pip install flask flask-cors`

### Frontend won't start?
- Make sure you're in the frontend directory
- Run `npm install` first
- Check if Node.js is installed: `node --version`

### Port already in use?
- Backend: Change port in `backend/app.py` (line with `app.run`)
- Frontend: React will automatically use port 3001 if 3000 is taken

### Models not found?
- Run `python train_models.py` first
- Check that `models/` folder exists with `.pkl` files

## 📱 What You'll See

1. **Overview** - Project stats and data distributions
2. **Data Exploration** - Interactive filters and charts
3. **Model Insights** - Feature importance
4. **Predictions** - Generate predictions
5. **Key Findings** - Discovered insights

Enjoy your dashboard! 🏢✨

