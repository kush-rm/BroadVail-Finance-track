import React, { useState, useEffect } from 'react';
import { FaPredictions, FaDownload, FaChartLine } from 'react-icons/fa';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Histogram } from 'recharts';
import '../styles/Predictions.css';
import '../styles/Error.css';

const Predictions = () => {
  const [predictions, setPredictions] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const generatePredictions = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post('/api/predictions');
      setPredictions(response.data);
      setLoading(false);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate predictions');
      setLoading(false);
    }
  };

  useEffect(() => {
    generatePredictions();
  }, []);

  const downloadCSV = () => {
    if (!predictions) return;
    
    const csv = [
      ['UBID', 'Time Window', 'Market', 'City', 'State', 'Predicted RevPAR Growth (%)'],
      ...predictions.predictions.map(p => [
        p.UBID,
        p.time_window_tag,
        p.MARKET,
        p.city,
        p.state,
        p.predicted_revpar_growth.toFixed(4)
      ])
    ].map(row => row.join(',')).join('\n');
    
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'predictions.csv';
    a.click();
    window.URL.revokeObjectURL(url);
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p>Generating predictions...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <div className="error">
          <h2>Error</h2>
          <p>{error}</p>
          <button className="btn" onClick={generatePredictions}>Try Again</button>
        </div>
      </div>
    );
  }

  if (!predictions) {
    return (
      <div className="predictions-container">
        <div className="hero-section">
          <FaPredictions className="hero-icon" />
          <h1 className="page-title">📈 Predictions</h1>
          <button className="btn btn-large" onClick={generatePredictions}>
            Generate Predictions
          </button>
        </div>
      </div>
    );
  }

  // Create histogram data
  const histogramData = predictions.predictions.map(p => p.predicted_revpar_growth);
  const bins = 30;
  const min = Math.min(...histogramData);
  const max = Math.max(...histogramData);
  const binWidth = (max - min) / bins;
  const histogram = Array(bins).fill(0).map((_, i) => ({
    range: `${(min + i * binWidth).toFixed(1)} - ${(min + (i + 1) * binWidth).toFixed(1)}`,
    count: 0,
    mid: min + (i + 0.5) * binWidth
  }));

  histogramData.forEach(value => {
    const binIndex = Math.min(Math.floor((value - min) / binWidth), bins - 1);
    histogram[binIndex].count++;
  });

  return (
    <div className="predictions-container">
      <div className="hero-section">
        <FaPredictions className="hero-icon" />
        <h1 className="page-title">📈 Predictions</h1>
        <p className="page-subtitle">Generated predictions for scoring data</p>
      </div>

      <div className="metrics-section">
        <div className="metric-card">
          <FaChartLine className="metric-icon" />
          <div className="metric-value">{predictions.summary.total.toLocaleString()}</div>
          <div className="metric-label">Total Predictions</div>
        </div>
        <div className="metric-card">
          <div className="metric-value">{predictions.summary.mean.toFixed(2)}%</div>
          <div className="metric-label">Mean Prediction</div>
        </div>
        <div className="metric-card">
          <div className="metric-value">{predictions.summary.min.toFixed(2)}%</div>
          <div className="metric-label">Min Prediction</div>
        </div>
        <div className="metric-card">
          <div className="metric-value">{predictions.summary.max.toFixed(2)}%</div>
          <div className="metric-label">Max Prediction</div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h2 className="card-title">Prediction Distribution</h2>
          <button className="btn btn-secondary" onClick={downloadCSV}>
            <FaDownload /> Download CSV
          </button>
        </div>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={histogram}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
            <XAxis 
              dataKey="range" 
              stroke="#a0aec0"
              angle={-45}
              textAnchor="end"
              height={100}
              interval={2}
            />
            <YAxis stroke="#a0aec0" />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: 'rgba(26, 31, 58, 0.95)',
                border: '1px solid rgba(74, 144, 226, 0.3)',
                borderRadius: '8px'
              }}
            />
            <Bar dataKey="count" fill="#4a90e2" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2 className="card-title">Top 20 Predicted Outperformers</h2>
        <div className="table-container">
          <table className="predictions-table">
            <thead>
              <tr>
                <th>Rank</th>
                <th>UBID</th>
                <th>Market</th>
                <th>City, State</th>
                <th>Time Window</th>
                <th>Predicted Growth (%)</th>
              </tr>
            </thead>
            <tbody>
              {predictions.top_predictions.map((pred, index) => (
                <tr key={pred.UBID}>
                  <td>{index + 1}</td>
                  <td className="ubid-cell">{pred.UBID.substring(0, 20)}...</td>
                  <td>{pred.MARKET}</td>
                  <td>{pred.city}, {pred.state}</td>
                  <td>
                    <span className={`time-badge ${pred.time_window_tag}`}>
                      {pred.time_window_tag === 'pre' ? 'Pre-COVID' : 'Post-COVID'}
                    </span>
                  </td>
                  <td className="growth-cell">{pred.predicted_revpar_growth.toFixed(2)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Predictions;

