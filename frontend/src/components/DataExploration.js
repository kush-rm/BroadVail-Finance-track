import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ScatterChart, Scatter, LineChart, Line, Cell } from 'recharts';
import '../styles/DataExploration.css';

const DataExploration = () => {
  const [markets, setMarkets] = useState([]);
  const [filters, setFilters] = useState({
    time_window: ['pre', 'post'],
    drivetime: [10, 15, 30],
    markets: []
  });
  const [data, setData] = useState(null);
  const [correlations, setCorrelations] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMarkets();
    fetchCorrelations();
  }, []);

  useEffect(() => {
    if (markets.length > 0 && filters.markets.length === 0) {
      setFilters(prev => ({ ...prev, markets: markets.slice(0, 5) }));
    }
  }, [markets]);

  useEffect(() => {
    if (filters.markets.length > 0) {
      fetchExplorationData();
    }
  }, [filters]);

  const fetchMarkets = async () => {
    try {
      const response = await axios.get('/api/markets');
      setMarkets(response.data);
    } catch (error) {
      console.error('Error fetching markets:', error);
    }
  };

  const fetchExplorationData = async () => {
    setLoading(true);
    try {
      const response = await axios.post('/api/explore', filters);
      setData(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching exploration data:', error);
      setLoading(false);
    }
  };

  const fetchCorrelations = async () => {
    try {
      const response = await axios.get('/api/features/correlation');
      setCorrelations(response.data);
    } catch (error) {
      console.error('Error fetching correlations:', error);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  if (loading && !data) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="exploration-container">
      <div className="hero-section">
        <h1 className="page-title">🔍 Data Exploration</h1>
        <p className="page-subtitle">Explore apartment performance data with interactive filters</p>
      </div>

      <div className="card filters-card">
        <h2 className="card-title">Filters</h2>
        <div className="filters-grid">
          <div className="filter-group">
            <label>Time Window</label>
            <div className="checkbox-group">
              <label>
                <input
                  type="checkbox"
                  checked={filters.time_window.includes('pre')}
                  onChange={(e) => {
                    if (e.target.checked) {
                      handleFilterChange('time_window', [...filters.time_window, 'pre']);
                    } else {
                      handleFilterChange('time_window', filters.time_window.filter(t => t !== 'pre'));
                    }
                  }}
                />
                Pre-COVID (2015-2020)
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={filters.time_window.includes('post')}
                  onChange={(e) => {
                    if (e.target.checked) {
                      handleFilterChange('time_window', [...filters.time_window, 'post']);
                    } else {
                      handleFilterChange('time_window', filters.time_window.filter(t => t !== 'post'));
                    }
                  }}
                />
                Post-COVID (2022-2025)
              </label>
            </div>
          </div>

          <div className="filter-group">
            <label>Drivetime (minutes)</label>
            <div className="checkbox-group">
              {[10, 15, 30].map(dt => (
                <label key={dt}>
                  <input
                    type="checkbox"
                    checked={filters.drivetime.includes(dt)}
                    onChange={(e) => {
                      if (e.target.checked) {
                        handleFilterChange('drivetime', [...filters.drivetime, dt]);
                      } else {
                        handleFilterChange('drivetime', filters.drivetime.filter(d => d !== dt));
                      }
                    }}
                  />
                  {dt} min
                </label>
              ))}
            </div>
          </div>

          <div className="filter-group">
            <label>Markets</label>
            <select
              multiple
              value={filters.markets}
              onChange={(e) => {
                const selected = Array.from(e.target.selectedOptions, option => option.value);
                handleFilterChange('markets', selected);
              }}
              className="market-select"
            >
              {markets.map(market => (
                <option key={market} value={market}>{market}</option>
              ))}
            </select>
          </div>
        </div>
        <div className="filter-summary">
          <strong>Filtered Records:</strong> {data?.count?.toLocaleString() || 0}
        </div>
      </div>

      {data && (
        <>
          {data.market_comparison && data.market_comparison.length > 0 && (
            <div className="card">
              <h2 className="card-title">Top Markets by RevPAR Growth</h2>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={data.market_comparison}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
                  <XAxis 
                    dataKey="MARKET" 
                    stroke="#a0aec0"
                    angle={-45}
                    textAnchor="end"
                    height={100}
                  />
                  <YAxis stroke="#a0aec0" />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: 'rgba(26, 31, 58, 0.95)',
                      border: '1px solid rgba(74, 144, 226, 0.3)',
                      borderRadius: '8px'
                    }}
                  />
                  <Bar dataKey="mean" fill="#4a90e2" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          {data.target_stats && (
            <div className="card">
              <h2 className="card-title">Filtered Data Statistics</h2>
              <div className="stats-grid">
                <div className="stat-item">
                  <div className="stat-label">Mean RevPAR Growth</div>
                  <div className="stat-value">{data.target_stats.mean.toFixed(2)}%</div>
                </div>
                <div className="stat-item">
                  <div className="stat-label">Std Deviation</div>
                  <div className="stat-value">{data.target_stats.std.toFixed(2)}%</div>
                </div>
                <div className="stat-item">
                  <div className="stat-label">Minimum</div>
                  <div className="stat-value">{data.target_stats.min.toFixed(2)}%</div>
                </div>
                <div className="stat-item">
                  <div className="stat-label">Maximum</div>
                  <div className="stat-value">{data.target_stats.max.toFixed(2)}%</div>
                </div>
              </div>
            </div>
          )}
        </>
      )}

      {correlations && (
        <div className="card">
          <h2 className="card-title">AARP Score Correlations with RevPAR Growth</h2>
          <ResponsiveContainer width="100%" height={500}>
            <BarChart 
              data={Object.entries(correlations)
                .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
                .slice(0, 15)
                .map(([name, value]) => ({ name: name.replace('aarp_score_', ''), value }))}
              layout="vertical"
            >
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(74, 144, 226, 0.1)" />
              <XAxis type="number" stroke="#a0aec0" />
              <YAxis dataKey="name" type="category" stroke="#a0aec0" width={150} />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(26, 31, 58, 0.95)',
                  border: '1px solid rgba(74, 144, 226, 0.3)',
                  borderRadius: '8px'
                }}
              />
              <Bar dataKey="value" fill="#4a90e2" radius={[0, 8, 8, 0]}>
                {Object.entries(correlations)
                  .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
                  .slice(0, 15)
                  .map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry[1] > 0 ? '#4a90e2' : '#ff6b6b'} />
                  ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
};

export default DataExploration;

