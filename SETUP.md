# Setup Guide

## Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install UI dependencies
cd ui
npm install
cd ..
```

## Data Preparation

Place your match JSONL files in the `data/` folder:
```
data/
├── match_3812.jsonl
└── match_3815.jsonl
```

Or in the root directory:
```
3812.jsonl
3815.jsonl
```

## Running the Pipeline

### 1. Generate Cross-Match Similarities

```bash
python run_cross_match_pipeline.py
```

This will:
- Extract and average positions per second for both matches
- Compute signatures using shared k-means model
- Find top-10 similar moments between matches
- Output: `outputs/cross_match_similarities.json`

### 2. Generate Sequence Similarities (Optional)

```bash
python run_sequence_pipeline.py
```

This will:
- Find similar n-consecutive frame sequences
- Output: `outputs/sequence_similarities.json`

### 3. Start the Application

**Terminal 1 - API Server:**
```bash
cd api
python server.py
```

**Terminal 2 - React UI:**
```bash
cd ui
npm start
```

Open `http://localhost:3000`

## UI Modes

The UI has two modes accessible via buttons at the top:

### Single Frame Mode
- Shows individual similar moments (1 second each)
- Side-by-side field comparison
- Fast browsing of similar formations

### Sequence Mode
- Shows similar n-consecutive frame sequences
- Frame-by-frame playback with timeline
- Auto-play through sequence
- Good for analyzing tactical patterns

## Configuration

### Sequence Length

Edit `src/08_sequence_similarity.py`:

```python
sequence_length = 3  # Change to 5 for 5-second sequences
```

### Number of Results

Edit `src/03_cross_match_similarity.py` or `src/08_sequence_similarity.py`:

```python
top_k = 10  # Change to 20 for more results
```

### Distance Threshold

Edit `src/08_sequence_similarity.py`:

```python
max_distance_threshold = 5.0  # Lower = more similar only
```

## Troubleshooting

### "No data files found"
- Ensure JSONL files are in `data/` or root directory
- Check file names match `match_3812.jsonl` format

### "API server not connecting"
- Ensure Flask server is running on port 5000
- Check for CORS errors in browser console

### "No sequences available"
- Run `python run_sequence_pipeline.py` first
- Check `outputs/sequence_similarities.json` exists

### "UI shows empty list"
- Ensure pipeline completed successfully
- Check `outputs/` folder for JSON files
- Restart API server to reload data

## Output Files

```
outputs/
├── match_3812_seconds.h5          # Averaged positions per second
├── match_3815_seconds.h5
├── match_3812_signatures.npz      # Feature vectors
├── match_3815_signatures.npz
├── cross_match_similarities.json  # Single frame results (~100-200 MB)
└── sequence_similarities.json     # Sequence results (~50-200 MB)
```

## Performance

- **Cross-match pipeline**: ~5-10 minutes for 2 matches
- **Sequence detection**: ~5-10 minutes depending on configuration
- **API startup**: ~2-5 seconds to load JSON
- **UI rendering**: Smooth 60fps

## Next Steps

- See `CROSS_MATCH_SETUP.md` for cross-match details
- See `SEQUENCE_SIMILARITY.md` for sequence detection guide
- See `SEQUENCE_QUICKSTART.md` for quick reference
