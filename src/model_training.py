"""
Model Training Module
Trains ensemble of models for RevPAR growth prediction
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.feature_selection import RFE, SelectFromModel
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import xgboost as xgb
import lightgbm as lgb
from catboost import CatBoostRegressor
import joblib
from pathlib import Path
import optuna
from optuna.samplers import TPESampler
import logging

logger = logging.getLogger(__name__)

class ModelTrainer:
    def __init__(self, models_dir='models', use_hyperparameter_tuning=False, use_feature_selection=False):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        self.models = {}
        self.scaler = RobustScaler()
        self.feature_names = None
        self.use_hyperparameter_tuning = use_hyperparameter_tuning
        self.use_feature_selection = use_feature_selection
        self.feature_selector = None
        self.best_params = {}
        
    def prepare_data(self, df, target_col='target'):
        """Prepare data for training"""
        # Separate features and target
        exclude_cols = [
            'UBID', target_col, 'REVPAR_2015', 'REVPAR_2020', 'REVPAR_2022', 'REVPAR_2025',
            'REVPAR_GROWTH_2015_2020_USD', 'REVPAR_GROWTH_2022_2025_USD',
            'REVPAR_GROWTH_2015_2020_PCT', 'REVPAR_GROWTH_2022_2025_PCT',
            'QTL_2015_2020_PCT_IN_MARKET', 'QTL_2022_2025_PCT_IN_MARKET',
            'time_window_tag', 'time_window_label', 'MARKET', 'mrkt_name', 'submrkt_name',
            'msa_title', 'city', 'state', 'zip_metro', 'state_metro'
        ]
        
        # Get feature columns
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        # Select only numeric features
        numeric_features = []
        for col in feature_cols:
            if df[col].dtype in [np.int64, np.float64]:
                numeric_features.append(col)
        
        X = df[numeric_features].copy()
        y = df[target_col].copy()
        
        # Handle infinite values
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(X.median())
        
        self.feature_names = numeric_features
        
        return X, y
    
    def tune_xgboost(self, X_train, y_train, X_val, y_val, n_trials=50):
        """Tune XGBoost hyperparameters using Optuna"""
        print("Tuning XGBoost hyperparameters...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 200, 1000),
                'max_depth': trial.suggest_int('max_depth', 4, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.2, log=True),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
                'gamma': trial.suggest_float('gamma', 0.0, 0.5),
                'reg_alpha': trial.suggest_float('reg_alpha', 0.0, 1.0),
                'reg_lambda': trial.suggest_float('reg_lambda', 0.0, 2.0),
                'random_state': 42,
                'n_jobs': -1
            }
            
            model = xgb.XGBRegressor(**params)
            model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                early_stopping_rounds=50,
                verbose=False
            )
            
            val_pred = model.predict(X_val)
            rmse = np.sqrt(mean_squared_error(y_val, val_pred))
            return rmse
        
        study = optuna.create_study(direction='minimize', sampler=TPESampler(seed=42))
        study.optimize(objective, n_trials=n_trials, show_progress_bar=True)
        
        self.best_params['xgb'] = study.best_params
        print(f"Best XGBoost RMSE: {study.best_value:.4f}")
        print(f"Best parameters: {study.best_params}")
        
        return study.best_params
    
    def train_xgboost(self, X_train, y_train, X_val, y_val, params=None):
        """Train XGBoost model"""
        print("Training XGBoost...")
        
        if params is None:
            params = {
                'n_estimators': 500,
                'max_depth': 8,
                'learning_rate': 0.05,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'min_child_weight': 3,
                'gamma': 0.1,
                'reg_alpha': 0.1,
                'reg_lambda': 1.0,
                'random_state': 42,
                'n_jobs': -1
            }
        
        model = xgb.XGBRegressor(**params)
        
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            early_stopping_rounds=50,
            verbose=False
        )
        
        return model
    
    def tune_lightgbm(self, X_train, y_train, X_val, y_val, n_trials=50):
        """Tune LightGBM hyperparameters using Optuna"""
        print("Tuning LightGBM hyperparameters...")
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 200, 1000),
                'max_depth': trial.suggest_int('max_depth', 4, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.2, log=True),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'min_child_samples': trial.suggest_int('min_child_samples', 5, 50),
                'reg_alpha': trial.suggest_float('reg_alpha', 0.0, 1.0),
                'reg_lambda': trial.suggest_float('reg_lambda', 0.0, 2.0),
                'random_state': 42,
                'n_jobs': -1,
                'verbose': -1
            }
            
            model = lgb.LGBMRegressor(**params)
            model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)]
            )
            
            val_pred = model.predict(X_val)
            rmse = np.sqrt(mean_squared_error(y_val, val_pred))
            return rmse
        
        study = optuna.create_study(direction='minimize', sampler=TPESampler(seed=42))
        study.optimize(objective, n_trials=n_trials, show_progress_bar=True)
        
        self.best_params['lgb'] = study.best_params
        print(f"Best LightGBM RMSE: {study.best_value:.4f}")
        print(f"Best parameters: {study.best_params}")
        
        return study.best_params
    
    def train_lightgbm(self, X_train, y_train, X_val, y_val, params=None):
        """Train LightGBM model"""
        print("Training LightGBM...")
        
        if params is None:
            params = {
                'n_estimators': 500,
                'max_depth': 8,
                'learning_rate': 0.05,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'min_child_samples': 20,
                'reg_alpha': 0.1,
                'reg_lambda': 1.0,
                'random_state': 42,
                'n_jobs': -1,
                'verbose': -1
            }
        
        model = lgb.LGBMRegressor(**params)
        
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)]
        )
        
        return model
    
    def tune_catboost(self, X_train, y_train, X_val, y_val, n_trials=50):
        """Tune CatBoost hyperparameters using Optuna"""
        print("Tuning CatBoost hyperparameters...")
        
        def objective(trial):
            params = {
                'iterations': trial.suggest_int('iterations', 200, 1000),
                'depth': trial.suggest_int('depth', 4, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.2, log=True),
                'l2_leaf_reg': trial.suggest_float('l2_leaf_reg', 1.0, 10.0),
                'random_seed': 42,
                'verbose': False
            }
            
            model = CatBoostRegressor(**params)
            model.fit(
                X_train, y_train,
                eval_set=(X_val, y_val),
                early_stopping_rounds=50
            )
            
            val_pred = model.predict(X_val)
            rmse = np.sqrt(mean_squared_error(y_val, val_pred))
            return rmse
        
        study = optuna.create_study(direction='minimize', sampler=TPESampler(seed=42))
        study.optimize(objective, n_trials=n_trials, show_progress_bar=True)
        
        self.best_params['cat'] = study.best_params
        print(f"Best CatBoost RMSE: {study.best_value:.4f}")
        print(f"Best parameters: {study.best_params}")
        
        return study.best_params
    
    def train_catboost(self, X_train, y_train, X_val, y_val, params=None):
        """Train CatBoost model"""
        print("Training CatBoost...")
        
        if params is None:
            params = {
                'iterations': 500,
                'depth': 8,
                'learning_rate': 0.05,
                'l2_leaf_reg': 3,
                'random_seed': 42,
                'verbose': False
            }
        
        model = CatBoostRegressor(**params)
        
        model.fit(
            X_train, y_train,
            eval_set=(X_val, y_val),
            early_stopping_rounds=50
        )
        
        return model
    
    def select_features(self, X_train, y_train, X_val, y_val, n_features=None):
        """Select features using importance-based selection"""
        print("Selecting features...")
        
        # Use XGBoost to get feature importance
        temp_model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1
        )
        temp_model.fit(X_train, y_train)
        
        # Select features based on importance
        if n_features is None:
            # Select top 80% of features
            n_features = max(int(len(self.feature_names) * 0.8), 50)
        
        self.feature_selector = SelectFromModel(temp_model, max_features=n_features, prefit=True)
        X_train_selected = self.feature_selector.transform(X_train)
        X_val_selected = self.feature_selector.transform(X_val)
        
        # Update feature names
        selected_mask = self.feature_selector.get_support()
        self.feature_names = [name for name, mask in zip(self.feature_names, selected_mask) if mask]
        
        print(f"Selected {len(self.feature_names)} features from {len(selected_mask)} original features")
        
        return X_train_selected, X_val_selected
    
    def time_aware_split(self, df, test_size=0.2):
        """Create time-aware train/validation split respecting time windows"""
        # Group by time_window_tag to ensure both periods are represented
        pre_data = df[df['time_window_tag'] == 'pre'].copy()
        post_data = df[df['time_window_tag'] == 'post'].copy()
        
        # Split each time window separately
        pre_train, pre_val = train_test_split(pre_data, test_size=test_size, random_state=42)
        post_train, post_val = train_test_split(post_data, test_size=test_size, random_state=42)
        
        # Combine
        train_data = pd.concat([pre_train, post_train], ignore_index=True)
        val_data = pd.concat([pre_val, post_val], ignore_index=True)
        
        return train_data, val_data
    
    def train_ensemble(self, X_train, y_train, X_val, y_val, df_train=None):
        """Train ensemble of models"""
        # Hyperparameter tuning if enabled
        xgb_params = None
        lgb_params = None
        cat_params = None
        
        if self.use_hyperparameter_tuning:
            print("\n" + "="*60)
            print("HYPERPARAMETER TUNING")
            print("="*60)
            xgb_params = self.tune_xgboost(X_train, y_train, X_val, y_val, n_trials=30)
            lgb_params = self.tune_lightgbm(X_train, y_train, X_val, y_val, n_trials=30)
            cat_params = self.tune_catboost(X_train, y_train, X_val, y_val, n_trials=30)
            print("="*60 + "\n")
        
        # Feature selection if enabled
        if self.use_feature_selection:
            X_train, X_val = self.select_features(X_train, y_train, X_val, y_val)
        
        # Train individual models
        xgb_model = self.train_xgboost(X_train, y_train, X_val, y_val, params=xgb_params)
        lgb_model = self.train_lightgbm(X_train, y_train, X_val, y_val, params=lgb_params)
        cat_model = self.train_catboost(X_train, y_train, X_val, y_val, params=cat_params)
        
        # Store models
        self.models['xgb'] = xgb_model
        self.models['lgb'] = lgb_model
        self.models['cat'] = cat_model
        
        # Evaluate models
        print("\nModel Performance:")
        for name, model in self.models.items():
            val_pred = model.predict(X_val)
            rmse = np.sqrt(mean_squared_error(y_val, val_pred))
            r2 = r2_score(y_val, val_pred)
            print(f"{name.upper()}: RMSE={rmse:.4f}, R²={r2:.4f}")
        
        return self.models
    
    def train_baseline_models(self, X_train, y_train, X_val, y_val):
        """Train baseline models for comparison"""
        logger.info("Training baseline models...")
        baseline_results = {}
        
        # Linear Regression
        try:
            lr_model = LinearRegression()
            lr_model.fit(X_train, y_train)
            lr_pred = lr_model.predict(X_val)
            lr_rmse = np.sqrt(mean_squared_error(y_val, lr_pred))
            lr_r2 = r2_score(y_val, lr_pred)
            baseline_results['linear_regression'] = {
                'model': lr_model,
                'rmse': lr_rmse,
                'r2': lr_r2
            }
            logger.info(f"Linear Regression - RMSE: {lr_rmse:.4f}, R²: {lr_r2:.4f}")
        except Exception as e:
            logger.warning(f"Failed to train Linear Regression: {str(e)}")
        
        # Ridge Regression
        try:
            ridge_model = Ridge(alpha=1.0)
            ridge_model.fit(X_train, y_train)
            ridge_pred = ridge_model.predict(X_val)
            ridge_rmse = np.sqrt(mean_squared_error(y_val, ridge_pred))
            ridge_r2 = r2_score(y_val, ridge_pred)
            baseline_results['ridge_regression'] = {
                'model': ridge_model,
                'rmse': ridge_rmse,
                'r2': ridge_r2
            }
            logger.info(f"Ridge Regression - RMSE: {ridge_rmse:.4f}, R²: {ridge_r2:.4f}")
        except Exception as e:
            logger.warning(f"Failed to train Ridge Regression: {str(e)}")
        
        # Random Forest
        try:
            rf_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
            rf_model.fit(X_train, y_train)
            rf_pred = rf_model.predict(X_val)
            rf_rmse = np.sqrt(mean_squared_error(y_val, rf_pred))
            rf_r2 = r2_score(y_val, rf_pred)
            baseline_results['random_forest'] = {
                'model': rf_model,
                'rmse': rf_rmse,
                'r2': rf_r2
            }
            logger.info(f"Random Forest - RMSE: {rf_rmse:.4f}, R²: {rf_r2:.4f}")
        except Exception as e:
            logger.warning(f"Failed to train Random Forest: {str(e)}")
        
        # Mean baseline (always predict mean)
        mean_pred = np.full_like(y_val, y_train.mean())
        mean_rmse = np.sqrt(mean_squared_error(y_val, mean_pred))
        mean_r2 = r2_score(y_val, mean_pred)
        baseline_results['mean_baseline'] = {
            'model': None,
            'rmse': mean_rmse,
            'r2': mean_r2,
            'prediction': y_train.mean()
        }
        logger.info(f"Mean Baseline - RMSE: {mean_rmse:.4f}, R²: {mean_r2:.4f}")
        
        self.baseline_results = baseline_results
        return baseline_results
    
    def predict_ensemble(self, X):
        """Make ensemble predictions (average of all models)"""
        # Apply feature selection if used
        if self.feature_selector is not None:
            X = self.feature_selector.transform(X)
        
        predictions = []
        for name, model in self.models.items():
            pred = model.predict(X)
            predictions.append(pred)
        
        # Average predictions
        ensemble_pred = np.mean(predictions, axis=0)
        return ensemble_pred
    
    def save_models(self):
        """Save trained models"""
        for name, model in self.models.items():
            filepath = self.models_dir / f'{name}_model.pkl'
            joblib.dump(model, filepath)
            print(f"Saved {name} model to {filepath}")
        
        # Save feature names
        if self.feature_names:
            joblib.dump(self.feature_names, self.models_dir / 'feature_names.pkl')
        
        # Save feature selector if used
        if self.feature_selector:
            joblib.dump(self.feature_selector, self.models_dir / 'feature_selector.pkl')
        
        # Save best parameters if tuning was used
        if self.best_params:
            joblib.dump(self.best_params, self.models_dir / 'best_params.pkl')
    
    def load_models(self):
        """Load trained models"""
        model_files = {
            'xgb': 'xgb_model.pkl',
            'lgb': 'lgb_model.pkl',
            'cat': 'cat_model.pkl'
        }
        
        for name, filename in model_files.items():
            filepath = self.models_dir / filename
            if filepath.exists():
                self.models[name] = joblib.load(filepath)
                print(f"Loaded {name} model from {filepath}")
        
        # Load feature names
        feature_file = self.models_dir / 'feature_names.pkl'
        if feature_file.exists():
            self.feature_names = joblib.load(feature_file)
        
        # Load feature selector if exists
        selector_file = self.models_dir / 'feature_selector.pkl'
        if selector_file.exists():
            self.feature_selector = joblib.load(selector_file)
            self.use_feature_selection = True
        
        # Load best parameters if exists
        params_file = self.models_dir / 'best_params.pkl'
        if params_file.exists():
            self.best_params = joblib.load(params_file)

