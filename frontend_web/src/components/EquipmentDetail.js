import React, { useRef, useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar } from 'react-chartjs-2';
import html2canvas from 'html2canvas';
import { jsPDF } from 'jspdf';
import API from '../services/api'; 

// Register ChartJS components
ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const EquipmentDetail = ({ selectedItem, fullData, csvPreview, datasetId }) => {
  const [chartMode, setChartMode] = useState('distribution');
  const [chartData, setChartData] = useState({ labels: [], datasets: [] });
  const printRef = useRef(); // Ref for PDF generation

  // --- Chart Logic ---
  useEffect(() => {
    let labels = [];
    let data = [];
    let label = '';

    if (chartMode === 'distribution') {
      const dist = {};
      fullData.forEach(d => dist[d.type] = (dist[d.type] || 0) + 1);
      labels = Object.keys(dist);
      data = Object.values(dist);
      label = 'Equipment Count';
    } else if (chartMode === 'selected' && selectedItem) {
      labels = ['Flowrate', 'Pressure', 'Temperature'];
      data = [selectedItem.flow, selectedItem.pressure, selectedItem.temp];
      label = `Metrics for ${selectedItem.name}`;
    }

    setChartData({
      labels,
      datasets: [{
        label: label,
        data: data,
        backgroundColor: 'rgba(79, 168, 255, 0.85)',
      }],
    });
  }, [chartMode, selectedItem, fullData]);

  // --- PDF Logic ---
  const handleClientPdf = async () => {
    const element = printRef.current;
    const canvas = await html2canvas(element, { scale: 1.5 });
    const imgData = canvas.toDataURL('image/png');
    const pdf = new jsPDF();
    pdf.addImage(imgData, 'PNG', 10, 10, 190, 0); // basic scaling
    pdf.save('report_client.pdf');
  };

  const handleServerPdf = async () => {
    if(!datasetId) return alert("No dataset ID available (Upload a file first)");
    try {
      const res = await API.post('report/', { dataset_id: datasetId }, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${datasetId}.pdf`);
      document.body.appendChild(link);
      link.click();
    } catch (err) {
      alert("Server PDF failed");
    }
  };

  return (
    <main className="right" ref={printRef}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
        <div>
          <h2>{selectedItem ? selectedItem.name : 'Select an equipment'}</h2>
          <div className="small" style={{ marginTop: '4px' }}>
            {selectedItem ? selectedItem.type : ''}
          </div>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button className="btn" onClick={() => setChartMode('selected')}>Visualize</button>
          <button className="btn" onClick={handleClientPdf}>PDF (Client)</button>
          <button className="btn" onClick={handleServerPdf}>PDF (Server)</button>
        </div>
      </div>

      {/* Image Section */}
      <div className="equip-pic" style={{ marginTop: '10px' }}>
        {selectedItem ? (
           <div style={{color: '#fff'}}>Image placeholder for {selectedItem.name}</div>
        ) : (
           <div id="fallback">Select item to view details</div>
        )}
      </div>

      {/* Stats Table */}
      <table>
        <tbody>
          <tr><th>Flowrate</th><td>{selectedItem ? selectedItem.flow : '—'}</td></tr>
          <tr><th>Pressure</th><td>{selectedItem ? selectedItem.pressure : '—'}</td></tr>
          <tr><th>Temperature</th><td>{selectedItem ? selectedItem.temp : '—'}</td></tr>
        </tbody>
      </table>

      {/* Chart Section */}
      <div className="chart-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div className="small">Chart View</div>
          <select 
            className="input" 
            style={{ width: '190px' }} 
            value={chartMode} 
            onChange={(e) => setChartMode(e.target.value)}
          >
            <option value="distribution">Type distribution</option>
            <option value="selected">Selected equipment metrics</option>
          </select>
        </div>
        <div style={{ height: '300px' }}>
          <Bar data={chartData} options={{ responsive: true, maintainAspectRatio: false }} />
        </div>
      </div>

      {/* CSV Preview */}
      <div className="section">
        <div className="small">CSV Preview</div>
        <pre id="preview" style={{ background: 'transparent', border: '1px solid var(--glass)', padding: '10px', borderRadius: '8px', maxHeight: '160px', overflow: 'auto' }}>
          {csvPreview || 'No CSV loaded'}
        </pre>
      </div>
    </main>
  );
};

export default EquipmentDetail;
