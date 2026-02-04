import React, { useState, useEffect } from 'react';
import SoccerField from './SoccerField';
import './SequenceViewer.css';

const SequenceViewer = ({ sequence }) => {
  const [currentFrame, setCurrentFrame] = useState(0);
  const [autoPlay, setAutoPlay] = useState(false);

  useEffect(() => {
    if (autoPlay && sequence && sequence.positions1 && sequence.positions1.length > 0) {
      const timer = setTimeout(() => {
        setCurrentFrame((prev) => (prev + 1) % sequence.sequence_length);
      }, 1000); // 1 second per frame
      return () => clearTimeout(timer);
    }
  }, [autoPlay, currentFrame, sequence]);

  // Safety checks
  if (!sequence) return null;
  if (!sequence.positions1 || !sequence.positions2) {
    return <div style={{color: '#ef4444', padding: '20px', textAlign: 'center'}}>
      No position data available for this sequence
    </div>;
  }
  if (sequence.positions1.length === 0 || sequence.positions2.length === 0) {
    return <div style={{color: '#ef4444', padding: '20px', textAlign: 'center'}}>
      Empty position data for this sequence
    </div>;
  }

  const sequenceLength = sequence.sequence_length;

  return (
    <div className="sequence-viewer">
      <div className="sequence-header">
        <h2>Sequence Comparison ({sequenceLength} frames)</h2>
        <div className="sequence-controls">
          <button onClick={() => setAutoPlay(!autoPlay)}>
            {autoPlay ? '⏸ Pause' : '▶ Play Sequence'}
          </button>
          <button 
            onClick={() => setCurrentFrame((prev) => Math.max(0, prev - 1))}
            disabled={currentFrame === 0}
          >
            ← Prev Frame
          </button>
          <span className="frame-counter">
            Frame {currentFrame + 1} / {sequenceLength}
          </span>
          <button 
            onClick={() => setCurrentFrame((prev) => Math.min(sequenceLength - 1, prev + 1))}
            disabled={currentFrame === sequenceLength - 1}
          >
            Next Frame →
          </button>
        </div>
      </div>

      <div className="sequence-comparison">
        <div className="sequence-side">
          <h3>
            Match {sequence.match1_id} - Frame {currentFrame + 1}
          </h3>
          <div className="time-info">
            {sequence.match1_start_time} → {sequence.match1_end_time}
            <br />
            <small>Second: {sequence.match1_seconds[currentFrame]}</small>
          </div>
          <SoccerField positions={sequence.positions1[currentFrame]} />
        </div>

        <div className="sequence-center">
          <div className="distance-badge">
            Avg Distance: {sequence.distance}
          </div>
          <div className="sequence-timeline">
            {Array.from({ length: sequenceLength }).map((_, i) => (
              <div
                key={i}
                className={`timeline-dot ${i === currentFrame ? 'active' : ''}`}
                onClick={() => setCurrentFrame(i)}
                title={`Frame ${i + 1}`}
              />
            ))}
          </div>
        </div>

        <div className="sequence-side">
          <h3>
            Match {sequence.match2_id} - Frame {currentFrame + 1}
          </h3>
          <div className="time-info">
            {sequence.match2_start_time} → {sequence.match2_end_time}
            <br />
            <small>Second: {sequence.match2_seconds[currentFrame]}</small>
          </div>
          <SoccerField positions={sequence.positions2[currentFrame]} />
        </div>
      </div>
    </div>
  );
};

export default SequenceViewer;
