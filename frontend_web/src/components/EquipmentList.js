import React from 'react';

const EquipmentList = ({ items, onSelect, selectedItem }) => {
  return (
    <div className="section">
      <div className="small" style={{ marginBottom: '8px' }}>Equipment list</div>
      <div id="equipList">
        {items.map((item, idx) => (
          <div 
            key={idx} 
            className={`equip-item ${selectedItem && selectedItem.name === item.name ? 'active' : ''}`}
            onClick={() => onSelect(item)}
          >
            <b>{item.name}</b>
            <div className="equip-meta">
              {item.Type} • Flow {item.Flowrate} • P {item.Pressure} • T {item.Temperature}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default EquipmentList;