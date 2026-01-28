import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Overview from './components/Overview';
import DataExploration from './components/DataExploration';
import ModelInsights from './components/ModelInsights';
import Predictions from './components/Predictions';
import KeyFindings from './components/KeyFindings';
import './styles/App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <div className="background-overlay"></div>
        <Navbar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/explore" element={<DataExploration />} />
            <Route path="/insights" element={<ModelInsights />} />
            <Route path="/predictions" element={<Predictions />} />
            <Route path="/findings" element={<KeyFindings />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;

