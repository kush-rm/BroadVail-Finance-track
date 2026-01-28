# React Frontend Setup

## 🎨 Beautiful Apartment-Themed Dashboard

This project now features a modern React frontend with beautiful apartment-themed backgrounds and professional UI design.

## 🚀 Quick Start

### 1. Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Frontend Dependencies
```bash
cd frontend
npm install
```

### 3. Train Models (if not already done)
```bash
python train_models.py
```

### 4. Start Backend Server
```bash
# Terminal 1
./start_backend.sh
# Or manually:
cd backend
python app.py
```

### 5. Start Frontend
```bash
# Terminal 2
./start_frontend.sh
# Or manually:
cd frontend
npm start
```

The app will open at **http://localhost:3000**

## 🏗️ Architecture

### Backend (Flask)
- **Port**: 5000
- **API Endpoints**: `/api/*`
- **Static Files**: Serves React build files

### Frontend (React)
- **Port**: 3000 (development)
- **Framework**: React 18
- **Charts**: Recharts
- **Icons**: React Icons
- **Styling**: Custom CSS with apartment-themed backgrounds

## 📱 Pages

1. **Overview** (`/`)
   - Project summary
   - Key metrics
   - Data distribution charts

2. **Data Exploration** (`/explore`)
   - Interactive filters
   - Market comparisons
   - Feature correlations

3. **Model Insights** (`/insights`)
   - Feature importance
   - Model architecture
   - Key insights

4. **Predictions** (`/predictions`)
   - Generate predictions
   - View top performers
   - Download CSV

5. **Key Findings** (`/findings`)
   - Discovered insights
   - Pre vs Post-COVID analysis
   - Performance summaries

## 🎨 Design Features

- **Apartment Backgrounds**: Beautiful Unsplash images of modern apartments
- **Dark Theme**: Professional dark color scheme
- **Gradient Accents**: Blue gradient highlights
- **Smooth Animations**: Hover effects and transitions
- **Responsive Design**: Works on all screen sizes

## 🔧 Development

### Backend API Endpoints

- `GET /api/health` - Health check
- `GET /api/overview` - Overview statistics
- `POST /api/explore` - Filtered data exploration
- `GET /api/features/correlation` - Feature correlations
- `GET /api/model/importance` - Feature importance
- `POST /api/predictions` - Generate predictions
- `GET /api/markets` - List of markets
- `GET /api/findings` - Key findings data

### Building for Production

```bash
cd frontend
npm run build
```

The build folder will be created and can be served by the Flask backend.

## 🐛 Troubleshooting

### CORS Errors
- Ensure Flask-CORS is installed: `pip install flask-cors`
- Backend should be running on port 5000

### Frontend Not Loading
- Check if backend is running
- Verify API endpoints are accessible
- Check browser console for errors

### Models Not Found
- Run `python train_models.py` first
- Ensure models are in `models/` directory

## 📦 Dependencies

### Backend
- Flask
- Flask-CORS
- pandas, numpy, scikit-learn
- xgboost, lightgbm, catboost

### Frontend
- React 18
- React Router
- Recharts
- Axios
- React Icons

## 🎯 Next Steps

1. Train models: `python train_models.py`
2. Start backend: `./start_backend.sh`
3. Start frontend: `./start_frontend.sh`
4. Open http://localhost:3000

Enjoy your beautiful apartment analytics dashboard! 🏢✨

