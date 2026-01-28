"""
Flask Backend API for BroadVail Finance Track
Serves data and predictions to React frontend
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sys
from pathlib import Path
import pandas as pd
import numpy as np
import logging
import traceback
from functools import wraps
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.model_training import ModelTrainer
import shap

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('backend/api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='../frontend/build', static_url_path='')
CORS(app)

# Global variables for caching
preprocessor = None
feature_engineer = None
trainer = None
train_data = None
scoring_data = None
prediction_cache = {}
api_cache = {
    'overview': {'data': None, 'timestamp': None},
    'markets': {'data': None, 'timestamp': None},
    'findings': {'data': None, 'timestamp': None},
    'correlations': {'data': None, 'timestamp': None},
    'importance': {'data': None, 'timestamp': None}
}
CACHE_TTL = 3600  # Cache TTL in seconds (1 hour)
prediction_stats = {
    'total_predictions': 0,
    'prediction_distribution': [],
    'last_prediction_time': None
}

def error_handler(f):
    """Decorator for error handling in API endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except FileNotFoundError as e:
            logger.error(f"File not found: {str(e)}")
            return jsonify({
                'error': 'Resource not found',
                'message': str(e),
                'type': 'FileNotFoundError'
            }), 404
        except ValueError as e:
            logger.error(f"Value error: {str(e)}")
            return jsonify({
                'error': 'Invalid input',
                'message': str(e),
                'type': 'ValueError'
            }), 400
        except KeyError as e:
            logger.error(f"Missing key: {str(e)}")
            return jsonify({
                'error': 'Missing required field',
                'message': str(e),
                'type': 'KeyError'
            }), 400
        except Exception as e:
            logger.error(f"Unexpected error in {f.__name__}: {str(e)}\n{traceback.format_exc()}")
            return jsonify({
                'error': 'Internal server error',
                'message': str(e),
                'type': type(e).__name__
            }), 500
    return decorated_function

def init_models():
    """Initialize models and data"""
    global preprocessor, feature_engineer, trainer, train_data, scoring_data
    
    if trainer is None:
        logger.info("Initializing models and data...")
        project_root = Path(__file__).parent.parent
        preprocessor = DataPreprocessor(data_dir=str(project_root))
        feature_engineer = FeatureEngineer()
        trainer = ModelTrainer(models_dir=str(project_root / 'models'))
        
        try:
            # Load data
            train_data, scoring_data = preprocessor.load_data()
            train_data = preprocessor.prepare_features(train_data, is_training=True)
            train_data = feature_engineer.engineer_all_features(train_data)
            
            # Load models
            trainer.load_models()
            logger.info("Models and data initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise
    
    return train_data, scoring_data, trainer, preprocessor, feature_engineer

@app.route('/api/health', methods=['GET'])
@error_handler
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'BroadVail API is running',
        'timestamp': datetime.now().isoformat()
    })

def get_cached_data(cache_key):
    """Get cached data if still valid"""
    if cache_key in api_cache:
        cache_entry = api_cache[cache_key]
        if cache_entry['data'] is not None and cache_entry['timestamp'] is not None:
            age = (datetime.now() - cache_entry['timestamp']).total_seconds()
            if age < CACHE_TTL:
                logger.info(f"Returning cached data for {cache_key} (age: {age:.1f}s)")
                return cache_entry['data']
    return None

def set_cached_data(cache_key, data):
    """Set cached data with current timestamp"""
    api_cache[cache_key] = {
        'data': data,
        'timestamp': datetime.now()
    }

@app.route('/api/overview', methods=['GET'])
@error_handler
def get_overview():
    """
    Get overview statistics
    
    Returns:
        JSON object with overview statistics including:
        - total_properties: Number of unique properties
        - total_records: Total number of records
        - markets: Number of unique markets
        - states: Number of unique states
        - time_window_dist: Distribution of time windows
        - drivetime_dist: Distribution of drivetimes
        - target_stats: Statistics on target variable
    """
    # Check cache
    cached = get_cached_data('overview')
    if cached is not None:
        return jsonify(cached)
    
    logger.info("Fetching overview statistics")
    train_data, _, _ = init_models()
    
    if train_data is None or len(train_data) == 0:
        raise ValueError("Training data is empty or not loaded")
    
    stats = {
        'total_properties': int(train_data['UBID'].nunique()),
        'total_records': int(len(train_data)),
        'markets': int(train_data['MARKET'].nunique()),
        'states': int(train_data['state'].nunique()),
        'time_window_dist': train_data['time_window_tag'].value_counts().to_dict(),
        'drivetime_dist': train_data['drivetime_minutes'].value_counts().to_dict(),
        'target_stats': {
            'mean': float(train_data['target'].mean()),
            'std': float(train_data['target'].std()),
            'min': float(train_data['target'].min()),
            'max': float(train_data['target'].max())
        } if 'target' in train_data.columns else None
    }
    
    logger.info(f"Overview stats: {stats['total_records']} records, {stats['total_properties']} properties")
    
    # Cache the result
    set_cached_data('overview', stats)
    
    return jsonify(stats)

@app.route('/api/explore', methods=['POST'])
@error_handler
def explore_data():
    """Explore data with filters"""
    filters = request.json or {}
    logger.info(f"Exploring data with filters: {filters}")
    
    train_data, _, _ = init_models()
    
    if train_data is None or len(train_data) == 0:
        raise ValueError("Training data is empty or not loaded")
    
    # Apply filters
    filtered = train_data.copy()
    
    if 'time_window' in filters and filters['time_window']:
        if not isinstance(filters['time_window'], list):
            raise ValueError("time_window must be a list")
        filtered = filtered[filtered['time_window_tag'].isin(filters['time_window'])]
    
    if 'drivetime' in filters and filters['drivetime']:
        if not isinstance(filters['drivetime'], list):
            raise ValueError("drivetime must be a list")
        filtered = filtered[filtered['drivetime_minutes'].isin(filters['drivetime'])]
    
    if 'markets' in filters and filters['markets']:
        if not isinstance(filters['markets'], list):
            raise ValueError("markets must be a list")
        filtered = filtered[filtered['MARKET'].isin(filters['markets'])]
    
    if len(filtered) == 0:
        logger.warning("No data matches the applied filters")
    
    # Get statistics
    stats = {
        'count': int(len(filtered)),
        'target_stats': {
            'mean': float(filtered['target'].mean()),
            'std': float(filtered['target'].std()),
            'min': float(filtered['target'].min()),
            'max': float(filtered['target'].max())
        } if 'target' in filtered.columns and len(filtered) > 0 else None
    }
    
    # Get market comparison
    if 'target' in filtered.columns and len(filtered) > 0:
        market_stats = filtered.groupby('MARKET')['target'].agg(['mean', 'std', 'count']).reset_index()
        market_stats = market_stats.sort_values('mean', ascending=False).head(10)
        stats['market_comparison'] = market_stats.to_dict('records')
    
    logger.info(f"Filtered data: {stats['count']} records")
    return jsonify(stats)

@app.route('/api/features/correlation', methods=['GET'])
@error_handler
def get_feature_correlations():
    """
    Get feature correlations with target variable
    
    Returns:
        JSON object mapping feature names to their correlation with target
    """
    # Check cache
    cached = get_cached_data('correlations')
    if cached is not None:
        return jsonify(cached)
    
    logger.info("Calculating feature correlations")
    train_data, _, _ = init_models()
    
    if train_data is None:
        raise ValueError("Training data not available")
    
    # Get AARP score correlations
    aarp_cols = [col for col in train_data.columns if col.startswith('aarp_score_') and col != 'aarp_score']
    
    correlations = {}
    if aarp_cols and 'target' in train_data.columns:
        for col in aarp_cols:
            corr = train_data[col].corr(train_data['target'])
            if not np.isnan(corr):
                correlations[col] = float(corr)
    
    # Sort by absolute correlation
    correlations = dict(sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True))
    
    # Cache the result
    set_cached_data('correlations', correlations)
    
    return jsonify(correlations)

@app.route('/api/model/importance', methods=['GET'])
@error_handler
def get_feature_importance():
    """
    Get feature importance from XGBoost model
    
    Returns:
        JSON object mapping feature names to their importance scores (top 20)
    """
    # Check cache
    cached = get_cached_data('importance')
    if cached is not None:
        return jsonify(cached)
    
    logger.info("Fetching feature importance")
    _, _, trainer = init_models()
    
    if not trainer.models or not trainer.feature_names:
        raise ValueError("Models not loaded")
    
    # Get importance from XGBoost
    if 'xgb' in trainer.models:
        xgb_model = trainer.models['xgb']
        if hasattr(xgb_model, 'feature_importances_'):
            importance = dict(zip(trainer.feature_names, xgb_model.feature_importances_.tolist()))
            # Sort by importance
            importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True)[:20])
            
            # Cache the result
            set_cached_data('importance', importance)
            
            return jsonify(importance)
    
    raise ValueError("Feature importance not available")

@app.route('/api/predictions', methods=['POST'])
@error_handler
def generate_predictions():
    """Generate predictions for scoring data"""
    logger.info("Generating predictions...")
    
    _, scoring_data, trainer = init_models()
    
    if not trainer.models:
        raise ValueError("Models not trained. Please run train_models.py first.")
    
    if scoring_data is None or len(scoring_data) == 0:
        raise ValueError("Scoring data is empty or not loaded")
    
    # Prepare scoring data
    _, _, _, preprocessor, feature_engineer = init_models()
    scoring_processed = preprocessor.prepare_features(scoring_data, is_training=False)
    scoring_processed = feature_engineer.engineer_all_features(scoring_processed)
    
    # Get features
    if trainer.feature_names:
        missing_features = set(trainer.feature_names) - set(scoring_processed.columns)
        if missing_features:
            logger.warning(f"Missing features in scoring data: {missing_features}")
        for feat in missing_features:
            scoring_processed[feat] = 0
        
        X_scoring = scoring_processed[trainer.feature_names].copy()
    else:
        X_scoring, _ = trainer.prepare_data(scoring_processed, target_col='target')
    
    X_scoring = X_scoring.replace([np.inf, -np.inf], np.nan)
    X_scoring = X_scoring.fillna(X_scoring.median())
    
    # Generate predictions
    predictions = trainer.predict_ensemble(X_scoring)
    
    # Update prediction monitoring stats
    prediction_stats['total_predictions'] += len(predictions)
    prediction_stats['prediction_distribution'].extend(predictions.tolist())
    prediction_stats['last_prediction_time'] = datetime.now().isoformat()
    
    # Keep only last 10000 predictions in memory
    if len(prediction_stats['prediction_distribution']) > 10000:
        prediction_stats['prediction_distribution'] = prediction_stats['prediction_distribution'][-10000:]
    
    # Create results
    required_cols = ['UBID', 'time_window_tag']
    available_cols = [col for col in required_cols if col in scoring_processed.columns]
    optional_cols = ['MARKET', 'city', 'state']
    available_cols.extend([col for col in optional_cols if col in scoring_processed.columns])
    
    results = scoring_processed[available_cols].copy()
    results['predicted_revpar_growth'] = predictions.tolist()
    
    # Get top predictions
    top_predictions = results.nlargest(20, 'predicted_revpar_growth')
    
    summary = {
        'total': len(predictions),
        'mean': float(predictions.mean()),
        'std': float(predictions.std()),
        'min': float(predictions.min()),
        'max': float(predictions.max()),
        'median': float(np.median(predictions)),
        'q25': float(np.percentile(predictions, 25)),
        'q75': float(np.percentile(predictions, 75))
    }
    
    logger.info(f"Generated {len(predictions)} predictions. Mean: {summary['mean']:.4f}, Std: {summary['std']:.4f}")
    
    return jsonify({
        'predictions': results.to_dict('records'),
        'summary': summary,
        'top_predictions': top_predictions.to_dict('records')
    })

@app.route('/api/markets', methods=['GET'])
@error_handler
def get_markets():
    """
    Get list of available markets
    
    Returns:
        JSON array of sorted market names
    """
    # Check cache
    cached = get_cached_data('markets')
    if cached is not None:
        return jsonify(cached)
    
    logger.info("Fetching markets list")
    train_data, _, _ = init_models()
    
    if train_data is None or 'MARKET' not in train_data.columns:
        raise ValueError("Market data not available")
    
    markets = sorted(train_data['MARKET'].unique().tolist())
    
    # Cache the result
    set_cached_data('markets', markets)
    
    return jsonify(markets)

@app.route('/api/findings', methods=['GET'])
@error_handler
def get_findings():
    """
    Get key findings and insights
    
    Returns:
        JSON object with:
        - pre_post_comparison: Comparison between pre-COVID and post-COVID periods
        - drivetime_comparison: Comparison across different drivetimes
    """
    # Check cache
    cached = get_cached_data('findings')
    if cached is not None:
        return jsonify(cached)
    
    logger.info("Fetching key findings")
    train_data, _, _ = init_models()
    
    if train_data is None:
        raise ValueError("Training data not available")
    
    findings = {
        'pre_post_comparison': None,
        'drivetime_comparison': None
    }
    
    if 'target' in train_data.columns:
        # Pre vs Post comparison
        comparison = train_data.groupby('time_window_tag')['target'].agg(['mean', 'std']).reset_index()
        findings['pre_post_comparison'] = comparison.to_dict('records')
        
        # Drivetime comparison
        if 'drivetime_minutes' in train_data.columns:
            drivetime_comp = train_data.groupby('drivetime_minutes')['target'].agg(['mean', 'std']).reset_index()
            findings['drivetime_comparison'] = drivetime_comp.to_dict('records')
    
    # Cache the result
    set_cached_data('findings', findings)
    
    return jsonify(findings)

@app.route('/api/model/monitoring', methods=['GET'])
@error_handler
def get_model_monitoring():
    """Get model monitoring statistics"""
    logger.info("Fetching model monitoring stats")
    
    stats = {
        'prediction_stats': prediction_stats.copy(),
        'model_status': 'loaded' if trainer and trainer.models else 'not_loaded',
        'cache_size': len(prediction_cache)
    }
    
    if prediction_stats['prediction_distribution']:
        dist = np.array(prediction_stats['prediction_distribution'])
        stats['prediction_stats']['recent_mean'] = float(dist.mean())
        stats['prediction_stats']['recent_std'] = float(dist.std())
        stats['prediction_stats']['recent_min'] = float(dist.min())
        stats['prediction_stats']['recent_max'] = float(dist.max())
    
    return jsonify(stats)

@app.route('/api/model/shap', methods=['POST'])
@error_handler
def get_shap_values():
    """Get SHAP values for model interpretability"""
    logger.info("Calculating SHAP values")
    
    train_data, _, trainer = init_models()
    
    if not trainer.models or 'xgb' not in trainer.models:
        raise ValueError("XGBoost model not loaded")
        
        # Get request data
        request_data = request.json or {}
        n_samples = request_data.get('n_samples', 100)  # Limit samples for performance
        
        # Prepare data
        _, _, _, preprocessor, feature_engineer = init_models()
        
        # Sample data for SHAP calculation
        sample_data = train_data.sample(min(n_samples, len(train_data)), random_state=42)
        sample_processed = preprocessor.prepare_features(sample_data, is_training=True)
        sample_processed = feature_engineer.engineer_all_features(sample_processed)
        
        # Get features
        if trainer.feature_names:
            missing_features = set(trainer.feature_names) - set(sample_processed.columns)
            for feat in missing_features:
                sample_processed[feat] = 0
            
            X_sample = sample_processed[trainer.feature_names].copy()
        else:
            X_sample, _ = trainer.prepare_data(sample_processed, target_col='target')
        
        X_sample = X_sample.replace([np.inf, -np.inf], np.nan)
        X_sample = X_sample.fillna(X_sample.median())
        
        # Apply feature selection if used
        if trainer.feature_selector is not None:
            X_sample = trainer.feature_selector.transform(X_sample)
        
        # Calculate SHAP values using XGBoost model
        xgb_model = trainer.models['xgb']
        
        # Use TreeExplainer for XGBoost
        explainer = shap.TreeExplainer(xgb_model)
        shap_values = explainer.shap_values(X_sample)
        
        # Get feature names (after selection if applicable)
        feature_names = trainer.feature_names if trainer.feature_names else X_sample.columns.tolist()
        
        # Calculate mean absolute SHAP values for feature importance
        mean_shap = np.abs(shap_values).mean(axis=0)
        shap_importance = dict(zip(feature_names, mean_shap.tolist()))
        shap_importance = dict(sorted(shap_importance.items(), key=lambda x: x[1], reverse=True)[:20])
        
        # Get base value (expected value)
        base_value = float(explainer.expected_value)
        
        # Return summary statistics
        logger.info(f"SHAP calculation complete for {len(X_sample)} samples")
        
        return jsonify({
            'shap_importance': shap_importance,
            'base_value': base_value,
            'n_samples': len(X_sample),
            'feature_names': feature_names[:20],  # Top 20 features
            'shap_values_sample': shap_values[:10].tolist() if len(shap_values) > 0 else []  # Sample of actual values
        })

# Serve React app
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and Path(app.static_folder, path).exists():
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)

