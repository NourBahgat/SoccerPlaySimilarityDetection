# FIFA Cross-Match Similarity Detection

Detects similar tactical moments **between different matches** using position clustering and spatial signatures. Supports both single-frame and sequence-based similarity detection.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt
cd ui && npm install && cd ..

# 2. Run cross-match pipeline
python run_cross_match_pipeline.py

# 3. (Optional) Run sequence detection
python run_sequence_pipeline.py

# 4. Start servers
# Terminal 1:
cd api && python server.py

# Terminal 2:
cd ui && npm start
```

Open `http://localhost:3000` and switch between modes!

## Features

-  **Cross-Match Analysis**: Compare tactical moments between different matches
-  **Sequence Detection**: Find similar 3-5 second tactical patterns
-  **Single Frame Mode**: Compare individual moments (1 second each)
-  **Interactive UI**: Side-by-side visualization with auto-play
-  **Translation-Invariant**: Formations compared regardless of field position

## Two Modes

### Single Frame Mode
Compares individual moments (1 second each). Good for:
- Kickoffs and restarts
- Set pieces
- Static formations

### Sequence Mode  
Compares n-consecutive frames (3-5+ seconds). Good for:
- Build-up plays
- Counter-attacks
- Tactical transitions

## Data

Put the per-match tracking files (JSONL, one frame per line) in a `data/` folder, named by match ID:

```
data/
├── match_3812.jsonl
└── match_3815.jsonl
```

Data files and generated `outputs/` are not tracked in this repository.

**Troubleshooting**
- *"No data files found"*: check that the files are in `data/` and follow the `match_<id>.jsonl` naming.
- *The UI shows no results*: run the pipeline(s) first, then restart `api/server.py` so it reloads the outputs.

## Configuration

### Sequence Length
Edit `src/08_sequence_similarity.py`:
```python
sequence_length = 3  # 3-second sequences (change to 5 for longer)
top_k = 5           # Top-5 similar sequences per query
stride = 1          # Check every second
```

### Cross-Match Results
Edit `src/03_cross_match_similarity.py`:
```python
top_k = 10  # Top-10 similar moments per second
```

## Project Structure

```
├── src/
│   ├── 01_extract_multi_match.py      # Extract & average positions
│   ├── 02_signatures_multi_match.py   # Compute features
│   ├── 03_cross_match_similarity.py   # Cross-match detection
│   └── 08_sequence_similarity.py      # Sequence detection
├── api/
│   └── server.py                      # Unified API (both modes)
├── ui/src/
│   ├── App.js                         # Main UI with mode switcher
│   └── components/
│       ├── SoccerField.js             # Field visualization
│       └── SequenceViewer.js          # Sequence playback
├── outputs/
│   ├── cross_match_similarities.json  # Single frame results
│   └── sequence_similarities.json     # Sequence results
└── run_cross_match_pipeline.py        # Main pipeline runner
```

## How It Works

1. **Extract**: Load JSONL → average 30 frames per second
2. **Signatures**: Compute k-means clusters (k=12), convex hull, ball features (~31D vector)
3. **Cross-Match**: Find top-k similar moments between matches using Euclidean distance
4. **Sequence**: Find similar n-consecutive frame patterns

## Performance

- Processing: ~5-10 minutes per match
- Cross-match: ~60,000 pairs (10 per second)
- Sequences: Depends on configuration
- UI: 60fps rendering

## Example Output

```
Top similar sequences:
1. Match 3812 [00:45-00:47] ↔ Match 3815 [01:20-01:22]: distance = 0.82
   → Similar build-up from defense

2. Match 3812 [12:30-12:32] ↔ Match 3815 [08:15-08:17]: distance = 1.12
   → Similar counter-attack patterns
```
