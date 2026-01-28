"""
Main training script
Trains ensemble models for RevPAR growth prediction
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np


def main():
    print("=" * 60)
    print("BroadVail Finance Track - Model Training")
    print("=" * 60)

    # Initialize components
    preprocessor = DataPreprocessor()
    feature_engineer = FeatureEngineer()
    # Enable hyperparameter tuning and feature selection
    trainer = ModelTrainer(
        models_dir="models",
        use_hyperparameter_tuning=True,  # Enable Optuna tuning
        use_feature_selection=True       # Enable feature selection
    )

    # Load data
    print("\n1. Loading data...")
    train_data, scoring_data = preprocessor.load_data()

    # Prepare training data
    print("\n2. Preparing training data...")
    train_data = preprocessor.prepare_features(train_data, is_training=True)

    # Feature engineering
    print("\n3. Engineering features...")
    train_data = feature_engineer.engineer_all_features(train_data)

    # Prepare features and target
    print("\n4. Preparing features for modeling...")
    X, y = trainer.prepare_data(train_data, target_col="target")

    print(f"   Features: {X.shape[1]}")
    print(f"   Samples: {X.shape[0]}")
    print(f"   Target range: [{y.min():.4f}, {y.max():.4f}]")
    print(f"   Target mean: {y.mean():.4f}, std: {y.std():.4f}")

    # Split data (time-aware split)
    print("\n5. Splitting data (time-aware)...")
    # Use time-aware split to respect time windows
    train_df, val_df = trainer.time_aware_split(train_data, test_size=0.2)
    
    # Use indices from split dataframes to subset features and target
    X_train = X.loc[train_df.index]
    X_val = X.loc[val_df.index]
    y_train = y.loc[train_df.index]
    y_val = y.loc[val_df.index]

    print(f"   Train: {X_train.shape[0]} samples")
    print(f"   Validation: {X_val.shape[0]} samples")
    print(f"   Train time windows: {train_df['time_window_tag'].value_counts().to_dict()}")
    print(f"   Val time windows: {val_df['time_window_tag'].value_counts().to_dict()}")

    # Train baseline models for comparison
    print("\n6. Training baseline models...")
    baseline_results = trainer.train_baseline_models(X_train, y_train, X_val, y_val)
    print("\nBaseline Model Performance:")
    for name, result in baseline_results.items():
        print(f"  {name}: RMSE={result['rmse']:.4f}, R²={result['r2']:.4f}")
    
    # Train models
    print("\n7. Training ensemble models...")
    models = trainer.train_ensemble(X_train, y_train, X_val, y_val, df_train=train_data)

    # Final evaluation
    print("\n8. Final ensemble evaluation...")
    ensemble_pred = trainer.predict_ensemble(X_val)
    rmse = np.sqrt(np.mean((y_val - ensemble_pred) ** 2))
    r2 = 1 - np.sum((y_val - ensemble_pred) ** 2) / np.sum((y_val - y_val.mean()) ** 2)

    print(f"   Ensemble RMSE: {rmse:.4f}")
    print(f"   Ensemble R²: {r2:.4f}")
    
    # Compare with baselines
    print("\n9. Comparison with baselines:")
    best_baseline_rmse = min([r['rmse'] for r in baseline_results.values()])
    improvement = ((best_baseline_rmse - rmse) / best_baseline_rmse) * 100
    print(f"   Best baseline RMSE: {best_baseline_rmse:.4f}")
    print(f"   Ensemble improvement: {improvement:.2f}%")

    # Save models
    print("\n10. Saving models...")
    trainer.save_models()

    print("\n" + "=" * 60)
    print("Training completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
