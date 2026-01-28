import React, { useState, useEffect } from 'react';
import { FaBrain, FaChartBar } from 'react-icons/fa';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import '../styles/ModelInsights.css';
import '../styles/Error.css';

const ModelInsights = () => {
  const [importance, setImportance] = useState(null);
  const [shapData, setShapData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [shapLoading, setShapLoading] = useState(false);

  useEffect(() => {
    fetchFeatureImportance();
    fetchSHAPValues();
  }, []);

  const fetchFeatureImportance = async () => {
    try {
      const response = await axios.get('/api/model/importance');
      setImportance(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching feature importance:', error);
      setLoading(false);
    }
  };

  const fetchSHAPValues = async () => {
    setShapLoading(true);
    try {
      const response = await axios.post('/api/model/shap', { n_samples: 100 });
      setShapData(response.data);
    } catch (error) {
      console.error('Error fetching SHAP values:', error);
    } finally {
      setShapLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  if (!importance) {
    return (
      <div className="error-container">
        <div className="error">
          <FaBrain className="error-icon" />
          <h2>Models Not Trained</h2>
          <p>Please run <code>python train_models.py</code> to train the models first.</p>
        </div>
      </div>
    );
  }

  const importanceData = Object.entries(importance)
    .sort((a, b) => b[1] - a[1])
    .map(([name, value]) => ({
      name: name.length > 30 ? name.substring(0, 30) + '...' : name,
      fullName: name,
      value: value
    }));

  return (
    <div className="insights-container">
      <div className="hero-section">
        <FaBrain className="hero-icon" />
        <h1 className="page-title">🤖 Model Insights</h1>
        <p className="page-subtitle">Understanding what drives apartment performance</p>
      </div>

      <div className="card">
        <h2 className="card-title">
          <FaChartBar /> Top 20 Feature Importances (XGBoost)
        </h2>
        <p className="card-description">
          These features have the strongest predictive power for RevPAR growth.
          Higher importance indicates greater influence on model predictions.
        </p>
        <ResponsiveContainer width="100%" height={600}>
          <BarChart 
            data={importanceData}
            layout="vertical"
            margin={{ top: 20, right: 30, left: 200, bottom: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
            <XAxis type="number" stroke="#a0aec0" />
            <YAxis 
              dataKey="name" 
              type="category" 
              stroke="#a0aec0"
              width={180}
              tick={{ fontSize: 12 }}
            />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: 'rgba(26, 31, 58, 0.95)',
                border: '1px solid rgba(74, 144, 226, 0.3)',
                borderRadius: '8px',
                color: '#cbd5e0'
              }}
              formatter={(value, name, props) => [
                value.toFixed(4),
                props.payload.fullName
              ]}
            />
            <Bar dataKey="value" fill="#4a90e2" radius={[0, 8, 8, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2 className="card-title">Model Architecture</h2>
        <div className="architecture-grid">
          <div className="arch-item">
            <h3>XGBoost</h3>
            <p>Gradient boosting with tree-based learning. Optimized for regression tasks with early stopping.</p>
            <ul>
              <li>n_estimators: 500</li>
              <li>max_depth: 8</li>
              <li>learning_rate: 0.05</li>
            </ul>
          </div>
          <div className="arch-item">
            <h3>LightGBM</h3>
            <p>Fast gradient boosting framework. Efficient handling of large datasets with categorical features.</p>
            <ul>
              <li>n_estimators: 500</li>
              <li>max_depth: 8</li>
              <li>learning_rate: 0.05</li>
            </ul>
          </div>
          <div className="arch-item">
            <h3>CatBoost</h3>
            <p>Gradient boosting with built-in categorical feature handling. Robust to overfitting.</p>
            <ul>
              <li>iterations: 500</li>
              <li>depth: 8</li>
              <li>learning_rate: 0.05</li>
            </ul>
          </div>
        </div>
        <div className="ensemble-info">
          <h3>Ensemble Approach</h3>
          <p>
            Final predictions are generated by averaging the predictions from all three models.
            This ensemble approach reduces overfitting and improves generalization by combining
            the strengths of different algorithms.
          </p>
        </div>
      </div>

      {shapData && (
        <div className="card">
          <h2 className="card-title">
            <FaChartBar /> SHAP Feature Importance
          </h2>
          <p className="card-description">
            SHAP (SHapley Additive exPlanations) values show the contribution of each feature to individual predictions.
            This provides a more nuanced view of feature importance compared to traditional methods.
          </p>
          {shapLoading ? (
            <div className="loading">
              <div className="spinner"></div>
            </div>
          ) : (
            <>
              <div className="shap-summary">
                <div className="shap-stat">
                  <span className="shap-label">Base Value (Expected):</span>
                  <span className="shap-value">{shapData.base_value.toFixed(4)}</span>
                </div>
                <div className="shap-stat">
                  <span className="shap-label">Samples Analyzed:</span>
                  <span className="shap-value">{shapData.n_samples}</span>
                </div>
              </div>
              <ResponsiveContainer width="100%" height={600}>
                <BarChart 
                  data={Object.entries(shapData.shap_importance)
                    .sort((a, b) => b[1] - a[1])
                    .map(([name, value]) => ({
                      name: name.length > 30 ? name.substring(0, 30) + '...' : name,
                      fullName: name,
                      value: value
                    }))}
                  layout="vertical"
                  margin={{ top: 20, right: 30, left: 200, bottom: 20 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
                  <XAxis type="number" stroke="#a0aec0" />
                  <YAxis 
                    dataKey="name" 
                    type="category" 
                    stroke="#a0aec0"
                    width={180}
                    tick={{ fontSize: 12 }}
                  />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(26, 31, 58, 0.95)',
                      border: '1px solid rgba(74, 144, 226, 0.3)',
                      borderRadius: '8px',
                      color: '#cbd5e0'
                    }}
                    formatter={(value, name, props) => [
                      value.toFixed(4),
                      props.payload.fullName
                    ]}
                  />
                  <Bar dataKey="value" fill="#9b59b6" radius={[0, 8, 8, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </>
          )}
        </div>
      )}

      <div className="card">
        <h2 className="card-title">Key Insights from Feature Importance</h2>
        <div className="insights-list">
          <div className="insight-item">
            <div className="insight-number">1</div>
            <div className="insight-content">
              <h4>Neighborhood Context Matters</h4>
              <p>AARP scores and neighborhood metrics are among the top predictors, showing that location quality significantly impacts performance.</p>
            </div>
          </div>
          <div className="insight-item">
            <div className="insight-number">2</div>
            <div className="insight-content">
              <h4>Supply Dynamics</h4>
              <p>Supply growth rates and baseline units are critical features, indicating market dynamics play a key role.</p>
            </div>
          </div>
          <div className="insight-item">
            <div className="insight-number">3</div>
            <div className="insight-content">
              <h4>Amenity Diversity</h4>
              <p>Engineered features like amenity density and food diversity show high importance, validating the 15-minute city concept.</p>
            </div>
          </div>
          <div className="insight-item">
            <div className="insight-number">4</div>
            <div className="insight-content">
              <h4>Time-Window Effects</h4>
              <p>Pre vs post-COVID indicators are important, confirming the shift in renter preferences.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelInsights;

