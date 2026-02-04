import React from 'react';
import './SoccerField.css';

const SoccerField = ({ positions }) => {
  // Field dimensions (standard FIFA field)
  const FIELD_WIDTH = 105; // meters
  const FIELD_HEIGHT = 68; // meters
  const SVG_WIDTH = 500;
  const SVG_HEIGHT = (FIELD_HEIGHT / FIELD_WIDTH) * SVG_WIDTH;
  
  // Debug: Log ball position
  if (positions && positions.length === 23) {
    const ballPos = positions[22];
    console.log('Ball position received:', ballPos);
  }
  
  // Scale factor
  const scaleX = SVG_WIDTH / FIELD_WIDTH;
  const scaleY = SVG_HEIGHT / FIELD_HEIGHT;
  
  // Convert field coordinates to SVG coordinates
  // Field center (0,0) -> SVG center
  const toSVG = (x, y) => {
    const svgX = (x + FIELD_WIDTH / 2) * scaleX;
    const svgY = (FIELD_HEIGHT / 2 - y) * scaleY; // Flip Y axis
    return { x: svgX, y: svgY };
  };
  
  // Split positions: 11 home, 11 away, 1 ball
  const homePositions = positions.slice(0, 11);
  const awayPositions = positions.slice(11, 22);
  const ballPosition = positions[22];
  
  return (
    <svg 
      className="soccer-field" 
      viewBox={`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`}
      preserveAspectRatio="xMidYMid meet"
    >
      {/* Field background */}
      <rect width={SVG_WIDTH} height={SVG_HEIGHT} fill="#1A5632" />
      
      {/* Field lines */}
      <g stroke="#7FD13B" strokeWidth="2" fill="none" opacity="0.8">
        {/* Outer boundary */}
        <rect x="10" y="10" width={SVG_WIDTH - 20} height={SVG_HEIGHT - 20} />
        
        {/* Center line */}
        <line 
          x1={SVG_WIDTH / 2} 
          y1="10" 
          x2={SVG_WIDTH / 2} 
          y2={SVG_HEIGHT - 10} 
        />
        
        {/* Center circle */}
        <circle 
          cx={SVG_WIDTH / 2} 
          cy={SVG_HEIGHT / 2} 
          r="40" 
        />
        <circle 
          cx={SVG_WIDTH / 2} 
          cy={SVG_HEIGHT / 2} 
          r="2" 
          fill="#7FD13B"
        />
        
        {/* Penalty areas */}
        <rect x="10" y={SVG_HEIGHT / 2 - 60} width="60" height="120" />
        <rect x={SVG_WIDTH - 70} y={SVG_HEIGHT / 2 - 60} width="60" height="120" />
        
        {/* Goal areas */}
        <rect x="10" y={SVG_HEIGHT / 2 - 30} width="25" height="60" />
        <rect x={SVG_WIDTH - 35} y={SVG_HEIGHT / 2 - 30} width="25" height="60" />
      </g>
      
      {/* Home players (blue) */}
      {homePositions.map((pos, i) => {
        const { x, y } = toSVG(pos[0], pos[1]);
        return (
          <g key={`home-${i}`}>
            <circle 
              cx={x} 
              cy={y} 
              r="8" 
              fill="#00A8E8" 
              stroke="white" 
              strokeWidth="2"
            />
            <text 
              x={x} 
              y={y + 1} 
              textAnchor="middle" 
              dominantBaseline="middle"
              fill="white" 
              fontSize="10" 
              fontWeight="bold"
            >
              {i + 1}
            </text>
          </g>
        );
      })}
      
      {/* Away players (red) */}
      {awayPositions.map((pos, i) => {
        const { x, y } = toSVG(pos[0], pos[1]);
        return (
          <g key={`away-${i}`}>
            <circle 
              cx={x} 
              cy={y} 
              r="8" 
              fill="#E63946" 
              stroke="white" 
              strokeWidth="2"
            />
            <text 
              x={x} 
              y={y + 1} 
              textAnchor="middle" 
              dominantBaseline="middle"
              fill="white" 
              fontSize="10" 
              fontWeight="bold"
            >
              {i + 1}
            </text>
          </g>
        );
      })}
      
      {/* Ball */}
      {ballPosition && (
        <g>
          <circle 
            cx={toSVG(ballPosition[0], ballPosition[1]).x} 
            cy={toSVG(ballPosition[0], ballPosition[1]).y} 
            r="6" 
            fill="#FFDD00" 
            stroke="#333" 
            strokeWidth="1.5"
          />
        </g>
      )}
    </svg>
  );
};

export default SoccerField;
