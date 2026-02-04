# Getting Started

## What This Does

Finds similar tactical moments between different soccer matches. You can compare:
- **Single moments** (1 second snapshots)
- **Sequences** (3-5 second tactical patterns)

## Installation

```bash
# Python dependencies
pip install -r requirements.txt

# UI dependencies
cd ui
npm install
cd ..
```

## Run It

### Step 1: Prepare Data

Put your match files in `data/` folder:
```
data/match_3812.jsonl
data/match_3815.jsonl
```

### Step 2: Generate Similarities

```bash
# Generate cross-match similarities (required)
python run_cross_match_pipeline.py

# Generate sequence similarities (optional)
python run_sequence_pipeline.py
```

### Step 3: Start Application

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

Open: `http://localhost:3000`

## Using the UI

### Mode Switcher
Click buttons at top to switch between:
- **Single Frame Mode** - Compare individual moments
- **Sequence Mode** - Compare tactical patterns over time

### Navigation
- **Previous/Next** - Browse through results
- **List** - Click any item to view
- **Auto-play** (Sequence mode) - Plays through frames automatically

### What You See
- **Side-by-side fields** - Blue = home team, Red = away team, White = ball
- **Distance score** - Lower = more similar
- **Time stamps** - When each moment occurred

## Configuration

Want longer sequences? Edit `src/08_sequence_similarity.py`:

```python
sequence_length = 5  # Change from 3 to 5 seconds
```

Want more results? Edit `src/03_cross_match_similarity.py`:

```python
top_k = 20  # Change from 10 to 20 results per second
```

## Troubleshooting

**"No data files found"**
- Check files are in `data/` folder
- File names should be `match_3812.jsonl` format

**"API not connecting"**
- Make sure Flask server is running (Terminal 1)
- Check it says "Running on http://localhost:5000"

**"Empty list in UI"**
- Run the pipeline first: `python run_cross_match_pipeline.py`
- Check `outputs/` folder has JSON files
- Restart API server

**"Sequence mode empty"**
- Run: `python run_sequence_pipeline.py`
- Check `outputs/sequence_similarities.json` exists

## What's Next?

- See `SETUP.md` for detailed setup
- See `SEQUENCE_SIMILARITY.md` for sequence configuration
- See `CROSS_MATCH_SETUP.md` for pipeline details

## Quick Reference

```bash
# Full workflow
pip install -r requirements.txt
cd ui && npm install && cd ..
python run_cross_match_pipeline.py
python run_sequence_pipeline.py
cd api && python server.py &
cd ui && npm start
```

## Output Files

```
outputs/
├── cross_match_similarities.json  # Single frame results
└── sequence_similarities.json     # Sequence results
```

These files are loaded by the API and displayed in the UI.
