import React, { useState, useEffect } from 'react';
import axios from 'axios';
import SequenceViewer from './components/SequenceViewer';
import SoccerField from './components/SoccerField';
import './App.css';

const API_URL = 'http://localhost:5000/api';

function App() {
  const [mode, setMode] = useState('sequence');
  const [sequences, setSequences] = useState([]);
  const [crossMatch, setCrossMatch] = useState([]);
  const [selectedItem, setSelectedItem] = useState(null);
  const [loading, setLoading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [message, setMessage] = useState('');
  const [stats, setStats] = useState(null);
  
  // Upload state
  const [match1File, setMatch1File] = useState(null);
  const [match2File, setMatch2File] = useState(null);
  const [sequenceLength, setSequenceLength] = useState(3);
  const [uploadComplete, setUploadComplete] = useState(false);
  const [uploadedMatches, setUploadedMatches] = useState({ match1_id: null, match2_id: null }); // Start with false to show upload

  useEffect(() => {
    // Load data on component mount
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [seqRes, crossRes, statsRes] = await Promise.all([
        axios.get(`${API_URL}/sequences/top?n=50`).catch(() => ({ data: { sequences: [] } })),
        axios.get(`${API_URL}/cross-match/top?n=50`).catch(() => ({ data: { similarities: [] } })),
        axios.get(`${API_URL}/sequences/stats`).catch(() => ({ data: null }))
      ]);
      
      const sequences = seqRes.data.sequences || [];
      const crossMatch = crossRes.data.similarities || [];
      
      // Debug: Check first sequence ball position
      if (sequences.length > 0 && sequences[0].positions1 && sequences[0].positions1[0]) {
        console.log('First sequence from API - full positions1[0]:', sequences[0].positions1[0]);
        console.log('First sequence ball position from API:', sequences[0].positions1[0][22]);
      }
      
      // Debug: Check first cross-match ball position
      if (crossMatch.length > 0 && crossMatch[0].positions1) {
        console.log('First cross-match from API - full positions1:', crossMatch[0].positions1);
        console.log('First cross-match ball position from API:', crossMatch[0].positions1[22]);
      }
      
      setSequences(sequences);
      setCrossMatch(crossMatch);
      setStats(statsRes.data);
      
      const items = mode === 'sequence' ? sequences : crossMatch;
      if (items && items.length > 0) {
        setSelectedItem(items[0]);
      } else {
        setSelectedItem(null);
      }
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async () => {
    if (!match1File || !match2File) {
      alert('Please select both match files');
      return;
    }

    try {
      setProcessing(true);
      setMessage('Uploading files...');
      
      // Upload files
      console.log('Uploading files...');
      const formData = new FormData();
      formData.append('match1', match1File);
      formData.append('match2', match2File);
      formData.append('sequence_length', sequenceLength);
      
      const uploadRes = await axios.post(`${API_URL}/upload`, formData);
      console.log('Upload response:', uploadRes.data);
      
      // Store uploaded match IDs
      setUploadedMatches({
        match1_id: uploadRes.data.match1_id,
        match2_id: uploadRes.data.match2_id
      });
      
      // Run pipeline
      setMessage('Running similarity detection pipeline...\nThis may take 5-10 minutes');
      console.log('Running pipeline...');
      const pipelineRes = await axios.post(`${API_URL}/run-pipeline`, {
        sequence_length: sequenceLength
      });
      console.log('Pipeline response:', pipelineRes.data);
      
      setMessage('Loading results...');
      setUploadComplete(true);
      await loadData();
      
      setMessage('Complete!');
      alert(`Pipeline completed successfully!\nMatches: ${uploadedMatches.match1_id} vs ${uploadedMatches.match2_id}\nCross-match: ${pipelineRes.data.cross_match_count} results\nSequences: ${pipelineRes.data.sequence_count} results`);
    } catch (error) {
      console.error('Error:', error);
      const errorMsg = error.response?.data?.details || error.response?.data?.error || error.message;
      const errorTrace = error.response?.data?.traceback;
      
      let fullError = 'Error processing files:\n\n' + errorMsg;
      if (errorTrace) {
        fullError += '\n\nDetails:\n' + errorTrace;
      }
      
      alert(fullError);
    } finally {
      setProcessing(false);
      setMessage('');
    }
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    const items = newMode === 'sequence' ? sequences : crossMatch;
    if (items && items.length > 0) {
      setSelectedItem(items[0]);
    }
  };

  const items = mode === 'sequence' ? sequences : crossMatch;

  return (
    <div className={`App ${!uploadComplete ? 'upload-page' : ''}`}>
      {/* Loading Modal */}
      {processing && (
        <div className="loading-modal-overlay">
          <div className="loading-modal">
            <div className="loading-spinner"></div>
            <h2>Processing Pipeline</h2>
            <p className="loading-message">{message}</p>
          </div>
        </div>
      )}

      <header className="header">
        <h1>Match Similarity Detection</h1>
        <p className="subtitle">Analyze tactical patterns across football matches</p>
      </header>

      {!uploadComplete ? (
        <div className="upload-section">
          <div className="upload-card">
            <h2>Upload Match Data</h2>
            <p>Upload two match JSONL files to analyze tactical similarities</p>
            
            <div className="upload-form">
              <div className="file-input-group">
                <label>Match 1 (JSONL)</label>
                <input
                  type="file"
                  accept=".jsonl"
                  onChange={(e) => setMatch1File(e.target.files[0])}
                  disabled={processing}
                />
                {match1File && <span className="file-name">{match1File.name}</span>}
              </div>

              <div className="file-input-group">
                <label>Match 2 (JSONL)</label>
                <input
                  type="file"
                  accept=".jsonl"
                  onChange={(e) => setMatch2File(e.target.files[0])}
                  disabled={processing}
                />
                {match2File && <span className="file-name">{match2File.name}</span>}
              </div>

              <div className="file-input-group">
                <label>Sequence Length (frames)</label>
                <input
                  type="number"
                  min="2"
                  max="10"
                  value={sequenceLength}
                  onChange={(e) => setSequenceLength(parseInt(e.target.value))}
                  disabled={processing}
                />
                <span className="help-text">Number of consecutive frames to compare</span>
              </div>

              <button
                className="upload-button"
                onClick={handleUpload}
                disabled={processing || !match1File || !match2File}
              >
                {processing ? 'Processing...' : 'Upload and Analyze'}
              </button>

              <button
                className="skip-button"
                onClick={() => {
                  setUploadComplete(true);
                  loadData();
                }}
                disabled={processing}
              >
                Skip Upload (Use Existing Data)
              </button>
            </div>
          </div>
        </div>
      ) : (
        <div className="main-layout">
          <div className="left-panel">
            <div className="mode-selector">
              <button
                className={mode === 'sequence' ? 'active' : ''}
                onClick={() => handleModeChange('sequence')}
              >
                Sequence Mode
              </button>
              <button
                className={mode === 'cross-match' ? 'active' : ''}
                onClick={() => handleModeChange('cross-match')}
              >
                Single Frame Mode
              </button>
            </div>

            {loading ? (
              <div className="loading-state">
                <div className="spinner"></div>
                <p>Loading data...</p>
              </div>
            ) : selectedItem ? (
              <div className="viewer-container">
                {mode === 'sequence' ? (
                  <SequenceViewer sequence={selectedItem} />
                ) : (
                  <div className="comparison-view">
                    <div className="field-wrapper">
                      <h3>Match {selectedItem.match1_id} - {selectedItem.match1_time}</h3>
                      <SoccerField positions={selectedItem.positions1} />
                    </div>
                    
                    <div className="distance-indicator">
                      <span className="distance-label">Similarity Distance</span>
                      <span className="distance-value">{selectedItem.distance.toFixed(4)}</span>
                    </div>

                    <div className="field-wrapper">
                      <h3>Match {selectedItem.match2_id} - {selectedItem.match2_time}</h3>
                      <SoccerField positions={selectedItem.positions2} />
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="empty-state">
                <p>No data available</p>
              </div>
            )}
          </div>

          <div className="right-panel">
            <div className="results-header">
              <h2>Top Similarities</h2>
              {stats && (
                <div className="stats-summary">
                  <span>{items.length} results</span>
                  {uploadedMatches.match1_id && uploadedMatches.match2_id ? (
                    <span>Matches: {uploadedMatches.match1_id} vs {uploadedMatches.match2_id}</span>
                  ) : stats.matches ? (
                    <span>Matches: {stats.matches.join(' vs ')}</span>
                  ) : null}
                </div>
              )}
            </div>

            <div className="results-grid">
              {items.map((item, index) => (
                <div
                  key={item.id}
                  className={`result-card ${selectedItem?.id === item.id ? 'selected' : ''}`}
                  onClick={() => setSelectedItem(item)}
                >
                  <div className="card-header">
                    <span className="card-rank">#{index + 1}</span>
                    <span className="card-distance">{item.distance.toFixed(3)}</span>
                  </div>
                  <div className="card-content">
                    <div className="card-match">
                      <span className="match-id">Match {item.match1_id}</span>
                      <span className="match-time">
                        {mode === 'sequence'
                          ? `${item.match1_start_time} - ${item.match1_end_time}`
                          : item.match1_time}
                      </span>
                    </div>
                    <div className="card-divider">vs</div>
                    <div className="card-match">
                      <span className="match-id">Match {item.match2_id}</span>
                      <span className="match-time">
                        {mode === 'sequence'
                          ? `${item.match2_start_time} - ${item.match2_end_time}`
                          : item.match2_time}
                      </span>
                    </div>
                  </div>
                  {mode === 'sequence' && (
                    <div className="card-footer">
                      {item.sequence_length} frames
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
