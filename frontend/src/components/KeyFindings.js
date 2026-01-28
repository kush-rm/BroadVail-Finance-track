import React, { useState, useEffect } from 'react';
import { FaLightbulb, FaChartBar } from 'react-icons/fa';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import '../styles/KeyFindings.css';

const KeyFindings = () => {
  const [findings, setFindings] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchFindings();
  }, []);

  const fetchFindings = async () => {
    try {
      const response = await axios.get('/api/findings');
      setFindings(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching findings:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  const keyInsights = [
    {
      title: "15-Minute City Effect",
      description: "Properties with balanced amenity access within 15-minute drivetime show more stable performance across both pre and post-COVID periods.",
      icon: "🏙️"
    },
    {
      title: "Post-COVID Shift",
      description: "High-end grocery stores and walkability scores became significantly more important. Transit accessibility gained importance in suburban areas.",
      icon: "🔄"
    },
    {
      title: "Supply Dynamics",
      description: "Areas with moderate supply growth (10-20%) outperformed extremes. Too little growth limits amenities; too much creates oversupply.",
      icon: "📊"
    },
    {
      title: "Transportation Patterns",
      description: "Pre-COVID: Proximity to transit stops was key. Post-COVID: Walkability and mixed land use became more important.",
      icon: "🚶"
    },
    {
      title: "Neighborhood Context",
      description: "AARP Livability Index scores, particularly Housing and Proximity domains, are strong predictors of performance.",
      icon: "🏘️"
    },
    {
      title: "Food Amenities",
      description: "Diversity of food options (not just quantity) matters. Mix of fast food, sit-down, and cafes shows better correlation with performance.",
      icon: "🍔"
    }
  ];

  return (
    <div className="findings-container">
      <div className="hero-section">
        <FaLightbulb className="hero-icon" />
        <h1 className="page-title">💡 Key Findings</h1>
        <p className="page-subtitle">Discoveries from our analysis</p>
      </div>

      <div className="insights-grid">
        {keyInsights.map((insight, index) => (
          <div key={index} className="insight-card">
            <div className="insight-icon">{insight.icon}</div>
            <h3>{insight.title}</h3>
            <p>{insight.description}</p>
          </div>
        ))}
      </div>

      {findings && (
        <>
          {findings.pre_post_comparison && (
            <div className="card">
              <h2 className="card-title">
                <FaChartBar /> Pre vs Post-COVID Performance Comparison
              </h2>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={findings.pre_post_comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
                  <XAxis 
                    dataKey="time_window_tag" 
                    stroke="#a0aec0"
                    tickFormatter={(value) => value === 'pre' ? 'Pre-COVID' : 'Post-COVID'}
                  />
                  <YAxis stroke="#a0aec0" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(26, 31, 58, 0.95)',
                      border: '1px solid rgba(74, 144, 226, 0.3)',
                      borderRadius: '8px'
                    }}
                    formatter={(value, name) => {
                      if (name === 'mean') return [`${value.toFixed(2)}%`, 'Mean RevPAR Growth'];
                      if (name === 'std') return [`±${value.toFixed(2)}%`, 'Std Deviation'];
                      return value;
                    }}
                  />
                  <Bar dataKey="mean" fill="#4a90e2" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          {findings.drivetime_comparison && (
            <div className="card">
              <h2 className="card-title">
                <FaChartBar /> Performance by Drivetime
              </h2>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={findings.drivetime_comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
                  <XAxis 
                    dataKey="drivetime_minutes" 
                    stroke="#a0aec0"
                    label={{ value: 'Drivetime (minutes)', position: 'insideBottom', offset: -5 }}
                  />
                  <YAxis stroke="#a0aec0" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(26, 31, 58, 0.95)',
                      border: '1px solid rgba(74, 144, 226, 0.3)',
                      borderRadius: '8px'
                    }}
                    formatter={(value, name) => {
                      if (name === 'mean') return [`${value.toFixed(2)}%`, 'Mean RevPAR Growth'];
                      if (name === 'std') return [`±${value.toFixed(2)}%`, 'Std Deviation'];
                      return value;
                    }}
                  />
                  <Bar dataKey="mean" fill="#4a90e2" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </>
      )}

      <div className="card">
        <h2 className="card-title">Model Performance Summary</h2>
        <div className="performance-info">
          <div className="perf-item">
            <h4>Ensemble Approach</h4>
            <p>Combines XGBoost, LightGBM, and CatBoost for robust predictions</p>
          </div>
          <div className="perf-item">
            <h4>Feature Engineering</h4>
            <p>50+ engineered features including interactions, aggregates, and polynomial terms</p>
          </div>
          <div className="perf-item">
            <h4>Validation Strategy</h4>
            <p>80/20 train-validation split with time-aware considerations</p>
          </div>
          <div className="perf-item">
            <h4>Evaluation Metric</h4>
            <p>RMSE optimization for RevPAR growth predictions on scoring data</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default KeyFindings;

