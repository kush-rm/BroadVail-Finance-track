"""
Prediction script
Generates predictions for scoring.csv
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer
import pandas as pd
import numpy as np

def main():
    print("=" * 60)
    print("BroadVail Finance Track - Generating Predictions")
    print("=" * 60)
    
    # Initialize components
    preprocessor = DataPreprocessor()
    feature_engineer = FeatureEngineer()
    trainer = ModelTrainer(models_dir='models')
    
    # Load models
    print("\n1. Loading trained models...")
    trainer.load_models()
    
    if not trainer.models:
        print("ERROR: No models found! Please run train_models.py first.")
        return
    
    # Load scoring data
    print("\n2. Loading scoring data...")
    _, scoring_data = preprocessor.load_data()
    
    # Prepare scoring data
    print("\n3. Preparing scoring data...")
    scoring_data = preprocessor.prepare_features(scoring_data, is_training=False)
    
    # Feature engineering
    print("\n4. Engineering features...")
    scoring_data = feature_engineer.engineer_all_features(scoring_data)
    
    # Prepare features
    print("\n5. Preparing features for prediction...")
    # Use the same feature columns from training
    if trainer.feature_names:
        # Ensure all training features exist in scoring data
        missing_features = set(trainer.feature_names) - set(scoring_data.columns)
        if missing_features:
            print(f"   Warning: Missing features: {missing_features}")
            for feat in missing_features:
                scoring_data[feat] = 0
        
        X_scoring = scoring_data[trainer.feature_names].copy()
    else:
        X_scoring, _ = trainer.prepare_data(scoring_data, target_col='target')
    
    # Handle infinite values
    X_scoring = X_scoring.replace([np.inf, -np.inf], np.nan)
    X_scoring = X_scoring.fillna(X_scoring.median())
    
    # Generate predictions
    print("\n6. Generating predictions...")
    predictions = trainer.predict_ensemble(X_scoring)
    
    # Create output dataframe
    print("\n7. Creating output file...")
    output = scoring_data[['UBID', 'time_window_tag']].copy()
    output['predicted_revpar_growth'] = predictions
    
    # Map to correct target column name
    output['REVPAR_GROWTH_2015_2020_PCT'] = np.where(
        output['time_window_tag'] == 'pre',
        predictions,
        np.nan
    )
    output['REVPAR_GROWTH_2022_2025_PCT'] = np.where(
        output['time_window_tag'] == 'post',
        predictions,
        np.nan
    )
    
    # Save predictions
    output_file = 'predictions.csv'
    output.to_csv(output_file, index=False)
    print(f"   Predictions saved to {output_file}")
    
    print(f"\n   Total predictions: {len(predictions)}")
    print(f"   Prediction range: [{predictions.min():.4f}, {predictions.max():.4f}]")
    print(f"   Prediction mean: {predictions.mean():.4f}, std: {predictions.std():.4f}")
    
    print("\n" + "=" * 60)
    print("Prediction completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()

