import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FaBuilding, FaChartLine, FaSearch, FaBrain, FaPredictions, FaLightbulb } from 'react-icons/fa';
import '../styles/Navbar.css';

const Navbar = () => {
  const location = useLocation();

  const navItems = [
    { path: '/', label: 'Overview', icon: <FaBuilding /> },
    { path: '/explore', label: 'Explore', icon: <FaSearch /> },
    { path: '/insights', label: 'Insights', icon: <FaBrain /> },
    { path: '/predictions', label: 'Predictions', icon: <FaPredictions /> },
    { path: '/findings', label: 'Findings', icon: <FaLightbulb /> },
  ];

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="navbar-brand">
          <FaBuilding className="brand-icon" />
          <span>BroadVail</span>
          <span className="brand-subtitle">Finance Track</span>
        </Link>
        
        <div className="navbar-links">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`nav-link ${location.pathname === item.path ? 'active' : ''}`}
            >
              {item.icon}
              <span>{item.label}</span>
            </Link>
          ))}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;

