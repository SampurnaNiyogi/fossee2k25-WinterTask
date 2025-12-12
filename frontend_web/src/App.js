import React, { useState, useEffect } from 'react';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import API from './services/api'; 
import './App.css';

// Register ChartJS
ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

function App() {
  // --- STATE ---
  const [token, setToken] = useState(localStorage.getItem('access_token'));
  const [theme, setTheme] = useState('dark');
  
  // Auth State
  const [isLoginView, setIsLoginView] = useState(true); // Toggle between Login and Signup
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState(''); // New field for signup
  const [authMessage, setAuthMessage] = useState({ type: '', text: '' }); // Consolidated error/success msg

  // Dashboard State
  const [tableData, setTableData] = useState([]);
  const [filteredData, setFilteredData] = useState([]);
  const [summary, setSummary] = useState(null);
  const [chartData, setChartData] = useState(null);
  const [chartOptions, setChartOptions] = useState({});
  const [searchText, setSearchText] = useState('');

  // History Modal
  const [showHistory, setShowHistory] = useState(false);
  const [historyRecords, setHistoryRecords] = useState([]);

  // --- HELPER: Get Name Robustly ---
  const getEquipmentName = (item) => {
    if (!item) return 'Unknown';
    const keys = ['Name', 'name', 'Equipment Name', 'EquipmentName', 'Equipment'];
    for (const key of keys) {
      if (item[key] !== undefined && item[key] !== null) {
        return item[key];
      }
    }
    return 'Unknown';
  };

  // --- EFFECTS ---
  useEffect(() => {
    document.body.className = theme;
  }, [theme]);

  useEffect(() => {
    if (token) {
      if (!chartData) updateChartEmpty();
      fetchHistory();
    }
  }, [token]);

  useEffect(() => {
    if (!searchText) {
      setFilteredData(tableData);
    } else {
      const lower = searchText.toLowerCase();
      const filtered = tableData.filter(row => 
        Object.values(row).some(val => String(val).toLowerCase().includes(lower))
      );
      setFilteredData(filtered);
    }
  }, [searchText, tableData]);

  // --- AUTH LOGIC ---

  const handleAuth = async () => {
    setAuthMessage({ type: '', text: '' });

    if (!username || !password) {
      return setAuthMessage({ type: 'error', text: 'Please fill in all fields' });
    }

    if (isLoginView) {
      // --- LOGIN FLOW ---
      try {
        const res = await API.post('token/', { username, password });
        const accessToken = res.data.access;
        localStorage.setItem('access_token', accessToken);
        setToken(accessToken);
      } catch (err) {
        setAuthMessage({ type: 'error', text: 'Invalid credentials or Server Error' });
      }
    } else {
      // --- SIGNUP FLOW ---
      if (password !== confirmPassword) {
        return setAuthMessage({ type: 'error', text: 'Passwords do not match' });
      }

      try {
        await API.post('register/', { username, password });
        setAuthMessage({ type: 'success', text: 'Registration successful! Please login.' });
        setIsLoginView(true); // Switch back to login view
        setPassword('');
        setConfirmPassword('');
      } catch (err) {
        const errorMsg = err.response?.data?.username 
          ? `Username: ${err.response.data.username[0]}` 
          : 'Registration failed. Try a different username.';
        setAuthMessage({ type: 'error', text: errorMsg });
      }
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    setToken(null);
    setTableData([]);
    setSummary(null);
    setUsername('');
    setPassword('');
  };

  // --- APP LOGIC ---

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await API.post('upload/', formData);
      loadDataToUI(res.data);
    } catch (err) {
      alert('Upload Failed: ' + (err.response?.data?.error || err.message));
    }
  };

  const loadDataToUI = (data) => {
    setSummary(data.summary);
    setTableData(data.table_data);
    setFilteredData(data.table_data); 
    plotDistribution(data.summary.type_distribution);
  };

  const fetchHistory = async () => {
    try {
      const res = await API.get('history/');
      setHistoryRecords(res.data);
    } catch (err) {
      console.log("History fetch failed", err);
    }
  };

  const loadHistoryItem = (record) => {
    if (record.table_data) {
      loadDataToUI({ summary: record.summary_data, table_data: record.table_data });
      setShowHistory(false);
      alert(`Loaded data from ${record.file_name}`);
    } else {
      alert('Old data format. Cannot load.');
    }
  };

  const downloadPDF = async () => {
    if (!tableData.length) return alert('No data available');
    try {
      const res = await API.post('report/', 
        { summary, table_data: tableData }, 
        { responseType: 'blob' }
      );
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'report.pdf');
      document.body.appendChild(link);
      link.click();
      alert("PDF Successfully Downloaded");
    } catch (err) {
      alert('Server PDF generation failed');
    }
  };

  // --- CHARTING ---
  const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      title: { display: true, color: theme === 'dark' ? '#e6eef6' : '#071425', font: { size: 16 } }
    },
    scales: {
      x: { ticks: { color: '#92a7c3' }, grid: { display: false } },
      y: { ticks: { color: '#92a7c3' }, grid: { color: 'rgba(146, 167, 195, 0.2)' } }
    }
  };

  const updateChartEmpty = () => {
    setChartData({
      labels: [],
      datasets: [{ label: 'No Data', data: [] }]
    });
    setChartOptions({ ...commonOptions, plugins: { title: { text: 'Upload Data to Visualize', display: true } } });
  };

  const plotDistribution = (dist) => {
    if (!dist) return updateChartEmpty();
    const labels = Object.keys(dist);
    const values = Object.values(dist);

    setChartData({
      labels,
      datasets: [{
        label: 'Count',
        data: values,
        backgroundColor: theme === 'dark' ? '#4fa8ff' : '#2563eb',
        borderRadius: 4
      }]
    });
    setChartOptions({
      ...commonOptions,
      plugins: { ...commonOptions.plugins, title: { display: true, text: 'General Data Overview (Distribution)' } }
    });
  };

  const plotDetails = (item) => {
    const labels = ['Flowrate', 'Pressure', 'Temperature'];
    const values = [item.Flowrate || item.flow || 0, item.Pressure || item.pressure || 0, item.Temperature || item.temp || 0];
    const bgColors = ['#4fa8ff', '#ff8055', '#22c55e'];

    setChartData({
      labels,
      datasets: [{
        data: values,
        backgroundColor: bgColors,
        borderRadius: 4
      }]
    });
    
    const name = getEquipmentName(item);
    setChartOptions({
      ...commonOptions,
      plugins: { ...commonOptions.plugins, title: { display: true, text: `Metrics for ${name}` } }
    });
  };

  // --- RENDER ---

  // 1. AUTH SCREEN (LOGIN / SIGNUP)
  if (!token) {
    return (
      <div className="login-container">
        <div className="login-card">
          <div>
            <h1 className="login-title">Equipment Visualizer</h1>
            <div className="login-sub">
              {isLoginView ? 'Sign in to access dashboard' : 'Create an account'}
            </div>
          </div>
          
          <input 
            className="input" 
            placeholder="Username" 
            value={username} onChange={e => setUsername(e.target.value)} 
          />
          <input 
            className="input" 
            placeholder="Password" 
            type="password" 
            value={password} onChange={e => setPassword(e.target.value)} 
            onKeyDown={e => e.key === 'Enter' && handleAuth()}
          />
          
          {/* Confirm Password only for Signup */}
          {!isLoginView && (
            <input 
              className="input" 
              placeholder="Confirm Password" 
              type="password" 
              value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)} 
              onKeyDown={e => e.key === 'Enter' && handleAuth()}
            />
          )}

          {authMessage.text && (
            <div className="error-msg" style={{ color: authMessage.type === 'error' ? '#ff5555' : '#4fa8ff' }}>
              {authMessage.text}
            </div>
          )}

          <button className="btn" onClick={handleAuth}>
            {isLoginView ? 'Login' : 'Sign Up'}
          </button>

          <div style={{ fontSize: '13px', marginTop: '10px' }}>
            {isLoginView ? "Don't have an account? " : "Already have an account? "}
            <span 
              style={{ color: 'var(--accent)', cursor: 'pointer', fontWeight: 'bold' }}
              onClick={() => {
                setIsLoginView(!isLoginView);
                setAuthMessage({ type: '', text: '' });
              }}
            >
              {isLoginView ? 'Sign up' : 'Login'}
            </span>
          </div>
        </div>
      </div>
    );
  }

  // 2. DASHBOARD SCREEN
  return (
    <div className="dashboard">
      {/* HEADER */}
      <div className="header">
        <div className="header-title">
          <h1>Analytics Dashboard</h1>
          <p>View parameters or search equipment</p>
        </div>
        <div className="controls">
          <input 
            className="input" 
            placeholder="Search equipment..." 
            value={searchText} 
            onChange={e => setSearchText(e.target.value)}
          />
          <button className="btn-ghost" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} title="Toggle Theme">
            {theme === 'dark' ? '☀' : '🌙'}
          </button>
          <button className="btn-ghost" onClick={handleLogout} title="Logout">
            Logout
          </button>
          <button className="btn-ghost" onClick={() => {
             fetchHistory(); 
             setShowHistory(true);
          }}>History</button>
          <button className="btn-ghost" onClick={() => plotDistribution(summary?.type_distribution)}>
            Show Distribution
          </button>
          {tableData.length > 0 && (
            <button className="btn" onClick={downloadPDF}>Download PDF</button>
          )}
          <label className="btn">
            Upload CSV
            <input type="file" hidden accept=".csv" onChange={handleUpload} />
          </label>
        </div>
      </div>

      {/* CHART */}
      <div className="chart-card">
        {chartData && <Bar data={chartData} options={chartOptions} />}
      </div>

      {/* TABLE */}
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Type</th>
              <th>Flowrate</th>
              <th>Pressure</th>
              <th>Temperature</th>
            </tr>
          </thead>
          <tbody>
            {filteredData.map((row, idx) => (
              <tr key={idx} onClick={() => plotDetails(row)}>
                <td>{getEquipmentName(row)}</td>
                <td>{row.Type || row.type}</td>
                <td>{row.Flowrate || row.flow}</td>
                <td>{row.Pressure || row.pressure}</td>
                <td>{row.Temperature || row.temp}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* HISTORY MODAL */}
      {showHistory && (
        <div className="modal-overlay" onClick={() => setShowHistory(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <h3>Upload History</h3>
            <div className="table-container" style={{maxHeight: '300px'}}>
              <table>
                <thead>
                  <tr>
                    <th>Uploaded At</th>
                    <th>File Name</th>
                  </tr>
                </thead>
                <tbody>
                  {historyRecords.map((rec, idx) => (
                    <tr key={idx} onDoubleClick={() => loadHistoryItem(rec)} title="Double click to load">
                      <td>{new Date(rec.uploaded_at).toLocaleString()}</td>
                      <td>{rec.file_name}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div style={{textAlign: 'center', color: 'var(--muted)', fontSize: '12px'}}>
              Double-click a row to load data
            </div>
            <button className="btn close-btn" onClick={() => setShowHistory(false)}>Close</button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;