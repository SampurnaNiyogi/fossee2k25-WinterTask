import React, { useState } from 'react';
import API from '../services/api';

const FileUpload = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
    };

    const handleUpload = async () => {
        if (!file) return alert("Please select a file");

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await API.post('upload/', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            alert('Upload Successful!');
            // Pass data back up to parent to update charts/lists
            onUploadSuccess(response.data); 
        } catch (error) {
            console.error(error);
            alert('Upload failed');
        }
    };

    return (
        <div className="file-section">
            <div className="file-row">
                <input type="file" onChange={handleFileChange} accept=".csv" />
            </div>
            <div className="buttons-row">
                <button onClick={handleUpload} className="btn upload-cta">
                    Upload
                </button>
            </div>
        </div>
    );
};

export default FileUpload;
