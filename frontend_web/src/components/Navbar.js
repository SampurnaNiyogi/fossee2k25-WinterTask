import React, { useState } from 'react';

const Navbar = ({ onSearch, toggleTheme, onSaveAuth }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  const handleAuth = () => {
    onSaveAuth(username, password);
  };

  return (
    <header>
      <div>
        <h1>Chemical Equipments</h1>
        <div className="headline">Powering Processes — Precision, Safety & Flow</div>
      </div>

      <div className="top-controls">
        <div className="top-search" role="search">
          <input 
            className="input" 
            placeholder="Search equipment..." 
            onChange={(e) => onSearch(e.target.value)} 
          />
        </div>

        <input 
          className="input" 
          placeholder="username" 
          style={{ width: '130px' }}
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />
        <input 
          className="input" 
          type="password" 
          placeholder="password" 
          style={{ width: '130px' }}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button className="btn" onClick={handleAuth}>Save Auth</button>

        <button className="icon-btn" onClick={toggleTheme} title="Toggle theme">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="5" />
            <path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42" />
          </svg>
        </button>
      </div>
    </header>
  );
};

export default Navbar;
