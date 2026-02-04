# Quick Start - New UI

## What's New

- Upload match files directly from the UI
- Automatic pipeline execution
- FIFA green theme
- Card-based results
- Professional design

## Setup

### 1. Install Dependencies

```bash
# Backend
cd api
pip install flask flask-cors

# Frontend
cd ui
npm install
```

### 2. Start Servers

**Terminal 1 - API:**
```bash
cd api
python server.py
```

**Terminal 2 - UI:**
```bash
cd ui
npm start
```

### 3. Open Browser

Navigate to: `http://localhost:3000`

## Using the UI

### Step 1: Upload Files

1. Click "Choose File" for Match 1
2. Select a `.jsonl` file
3. Click "Choose File" for Match 2
4. Select another `.jsonl` file
5. Set sequence length (default: 3)
6. Click "Upload and Analyze"

### Step 2: Wait for Processing

- Pipeline runs automatically
- Takes 5-10 minutes
- Progress indicator shows status

### Step 3: View Results

- **Left Panel**: Main viewer
  - Switch between Sequence/Single Frame modes
  - View field visualizations
- **Right Panel**: Top similarities
  - Click any card to view
  - Ranked by similarity distance

## Features

### Upload Section
- Two file inputs for match data
- Sequence length configuration
- One-click processing

### Main Viewer
- Mode selector (Sequence/Single Frame)
- Side-by-side field comparison
- Distance indicator

### Results Panel
- Top 50 similarities
- Clickable cards
- Ranked display
- Match info and timestamps

## Color Theme

**FIFA Green Palette:**
- Primary: #00A651
- Dark: #006837
- Light: #7FD13B
- Accent: #B8E986

**Field Colors:**
- Grass: #1A5632
- Lines: #7FD13B
- Home: Blue (#00A8E8)
- Away: Red (#E63946)
- Ball: Yellow (#FFDD00)

## Tips

1. **File Format**: Only `.jsonl` files accepted
2. **Sequence Length**: 3-5 frames recommended
3. **Processing Time**: Larger files take longer
4. **Results**: Top 50 most similar shown
5. **Cards**: Click to view in main viewer

## Troubleshooting

**"API not running"**
- Start API server: `cd api && python server.py`

**"Upload failed"**
- Check file format (.jsonl)
- Ensure both files selected

**"Pipeline timeout"**
- Files too large (> 200k frames)
- Increase timeout in server.py

**"No results"**
- Pipeline may have failed
- Check API terminal for errors

## Keyboard Shortcuts

- **Arrow Keys**: Navigate results (coming soon)
- **Space**: Play/pause sequence (coming soon)
- **Esc**: Close viewer (coming soon)

## Next Steps

- Try different sequence lengths
- Compare multiple matches
- Export results (coming soon)
- Share findings

Enjoy the new UI! 🎯
