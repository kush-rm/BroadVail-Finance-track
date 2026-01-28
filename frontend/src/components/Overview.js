import React, { useState, useEffect } from 'react';
import { FaBuilding, FaDatabase, FaMapMarkerAlt, FaFlag } from 'react-icons/fa';
import axios from 'axios';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import '../styles/Overview.css';

const Overview = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchOverview();
  }, []);

  const fetchOverview = async () => {
    try {
      const response = await axios.get('/api/overview');
      setData(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching overview:', error);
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

  if (!data) {
    return <div className="error">Failed to load data</div>;
  }

  const timeWindowData = Object.entries(data.time_window_dist || {}).map(([name, value]) => ({
    name: name === 'pre' ? 'Pre-COVID' : 'Post-COVID',
    value
  }));

  const drivetimeData = Object.entries(data.drivetime_dist || {}).map(([name, value]) => ({
    name: `${name} min`,
    value
  }));

  const COLORS = ['#4a90e2', '#50c878', '#ff6b6b', '#ffa500'];

  return (
    <div className="overview-container">
      <div className="hero-section">
        <h1 className="hero-title">🏢 BroadVail Finance Track</h1>
        <p className="hero-subtitle">Apartment Performance Prediction & Analysis</p>
        <p className="hero-description">
          Predicting apartment property outperformance using RevPAR growth analysis.
          Exploring how neighborhood amenities and renter preferences changed pre and post-COVID.
        </p>
      </div>

      <div className="metrics-section">
        <div className="metric-card">
          <FaBuilding className="metric-icon" />
          <div className="metric-value">{data.total_properties?.toLocaleString()}</div>
          <div className="metric-label">Total Properties</div>
        </div>
        <div className="metric-card">
          <FaDatabase className="metric-icon" />
          <div className="metric-value">{data.total_records?.toLocaleString()}</div>
          <div className="metric-label">Total Records</div>
        </div>
        <div className="metric-card">
          <FaMapMarkerAlt className="metric-icon" />
          <div className="metric-value">{data.markets}</div>
          <div className="metric-label">Markets</div>
        </div>
        <div className="metric-card">
          <FaFlag className="metric-icon" />
          <div className="metric-value">{data.states}</div>
          <div className="metric-label">States</div>
        </div>
      </div>

      <div className="cards-grid">
        <div className="card">
          <h2 className="card-title">Time Window Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={timeWindowData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {timeWindowData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h2 className="card-title">Drivetime Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={drivetimeData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
              <XAxis dataKey="name" stroke="#a0aec0" />
              <YAxis stroke="#a0aec0" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(26, 31, 58, 0.95)',
                  border: '1px solid rgba(74, 144, 226, 0.3)',
                  borderRadius: '8px'
                }}
              />
              <Bar dataKey="value" fill="#4a90e2" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {data.target_stats && (
        <div className="card">
          <h2 className="card-title">Target Variable Statistics</h2>
          <div className="stats-grid">
            <div className="stat-item">
              <div className="stat-label">Mean</div>
              <div className="stat-value">{data.target_stats.mean.toFixed(2)}%</div>
            </div>
            <div className="stat-item">
              <div className="stat-label">Std Dev</div>
              <div className="stat-value">{data.target_stats.std.toFixed(2)}%</div>
            </div>
            <div className="stat-item">
              <div className="stat-label">Min</div>
              <div className="stat-value">{data.target_stats.min.toFixed(2)}%</div>
            </div>
            <div className="stat-item">
              <div className="stat-label">Max</div>
              <div className="stat-value">{data.target_stats.max.toFixed(2)}%</div>
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <h2 className="card-title">Problem Statement</h2>
        <div className="problem-statement">
          <h3>Objective:</h3>
          <ul>
            <li>Predict which apartment properties outperform their peers on RevPAR growth</li>
            <li>Discover which combinations of amenities, neighborhood context, and travel-time definitions best explain outperformance</li>
          </ul>
          
          <h3>Key Challenge:</h3>
          <ul>
            <li><strong>Pre-COVID (2015-2020):</strong> Renters prioritized proximity to downtown jobs</li>
            <li><strong>Post-COVID (2022-2025):</strong> Hybrid work shifted preferences toward neighborhood amenities</li>
            <li><strong>Low Persistence:</strong> Only ~20% of properties stayed in the same RevPAR quartile</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default Overview;

