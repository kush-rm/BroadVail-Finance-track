# BroadVail Finance Track - Apartment Performance Prediction

## 🏆 Hackathon Project Overview

This project predicts apartment property outperformance using RevPAR growth as the target metric, analyzing how neighborhood amenities, travel-time definitions, and renter preferences changed pre- and post-COVID.

## 📋 Problem Statement

**Objective:**
1. **Predict** which properties outperform their peers on RevPAR growth
2. **Discover** which combinations of amenities, neighborhood context, and travel-time definitions best explain outperformance

**Key Insights:**
- Pre-COVID (2015-2020): Renters prioritized proximity to downtown jobs
- Post-COVID (2022-2025): Hybrid work shifted preferences toward neighborhood amenities and longer travel times
- Low persistence: Only ~20% of properties stayed in the same RevPAR quartile between periods

## 🚀 Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Run the Application

**React Frontend (Recommended):**
```bash
# Terminal 1: Start backend
cd backend
python app.py

# Terminal 2: Start frontend
cd frontend
npm install
npm start
```

Open http://localhost:3000 in your browser

### Train Models

```bash
python train_models.py
```

### Generate Predictions

```bash
python predict.py
```

## 📁 Project Structure

```
broadvail_datathon_challenge/
├── data/
│   ├── master_panel_drv10.csv
│   ├── master_panel_drv15.csv
│   ├── master_panel_drv30.csv
│   ├── scoring.csv
│   └── dictionary.csv
├── notebooks/
│   └── exploratory_analysis.ipynb
├── models/
│   ├── xgboost_model.pkl
│   ├── lightgbm_model.pkl
│   └── ensemble_model.pkl
├── src/
│   ├── data_preprocessing.py
│   ├── feature_engineering.py
│   └── model_training.py
├── backend/
│   └── app.py              # Flask API server
├── frontend/               # React application
│   ├── src/
│   │   ├── components/     # React components
│   │   └── styles/         # CSS files
│   └── package.json
├── train_models.py
├── predict.py
└── requirements.txt
```

## 🎯 Model Approach

### Technical Rigor
- **Ensemble Methods**: XGBoost, LightGBM, CatBoost
- **Feature Engineering**: Interaction terms, polynomial features, time-window specific features
- **Handling Skewness**: Log transformation, robust scaling
- **Cross-Validation**: Time-aware CV to prevent data leakage

### Key Features
1. **Travel-Time Specific Features**: Separate models for 10/15/30-minute drivetimes
2. **Time-Window Analysis**: Pre vs Post-COVID feature importance
3. **Amenity Clustering**: Grouped amenities by category (food, social, transportation)
4. **Neighborhood Context**: AARP scores, supply/demand metrics, own-rent spreads

## 📊 Evaluation

- **Metric**: RMSE on RevPAR Growth predictions
- **Target**: Minimize RMSE on `scoring.csv` predictions

## 🔍 Key Findings

1. **15-minute city effect**: Properties with balanced amenity access (15-min drivetime) show more stable performance
2. **Post-COVID shift**: High-end grocery stores and walkability scores became more important
3. **Supply dynamics**: Areas with moderate supply growth (10-20%) outperformed extremes
4. **Transportation**: Transit accessibility scores correlate with post-COVID outperformance

## 👥 Team

Built for Rice Datathon 2026 - BroadVail Finance Track

