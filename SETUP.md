# Setup Instructions

## Prerequisites

- Python 3.8 or higher
- pip package manager

## Installation Steps

### 1. Clone/Navigate to Project Directory
```bash
cd broadvail_datathon_challenge
```

### 2. Create Virtual Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify Data Files
Ensure the following CSV files are in the project root:
- `master_panel_drv10.csv`
- `master_panel_drv15.csv`
- `master_panel_drv30.csv`
- `scoring.csv`
- `dictionary.csv`

### 5. Train Models
```bash
python train_models.py
```

This will:
- Load and preprocess all data
- Engineer features
- Train XGBoost, LightGBM, and CatBoost models
- Save models to `models/` directory

**Expected time**: 5-15 minutes depending on hardware

### 6. Generate Predictions
```bash
python predict.py
```

This will:
- Load trained models
- Process scoring data
- Generate predictions
- Save to `predictions.csv`

### 7. Launch Dashboard
```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser

## Quick Start (All-in-One)

```bash
./quick_start.sh
```

## Troubleshooting

### Issue: ModuleNotFoundError
**Solution**: Ensure you're in the project root directory and virtual environment is activated

### Issue: FileNotFoundError for CSV files
**Solution**: Ensure CSV files are in the project root directory

### Issue: Models not found
**Solution**: Run `python train_models.py` first to train the models

### Issue: Memory errors during training
**Solution**: Reduce `n_estimators` in model_training.py or use a machine with more RAM

## Project Structure

```
broadvail_datathon_challenge/
├── master_panel_drv10.csv      # Training data (10-min drivetime)
├── master_panel_drv15.csv      # Training data (15-min drivetime)
├── master_panel_drv30.csv      # Training data (30-min drivetime)
├── scoring.csv                 # Test data for predictions
├── dictionary.csv              # Data dictionary
├── src/                        # Source code
│   ├── data_preprocessing.py
│   ├── feature_engineering.py
│   └── model_training.py
├── models/                     # Trained models (created after training)
├── app.py                      # Streamlit dashboard
├── train_models.py             # Training script
├── predict.py                  # Prediction script
└── requirements.txt            # Dependencies
```

## Next Steps

1. Review `PROJECT_SUMMARY.md` for detailed project information
2. Explore the dashboard at http://localhost:8501
3. Check `predictions.csv` for generated predictions
4. Review model performance metrics in the dashboard

