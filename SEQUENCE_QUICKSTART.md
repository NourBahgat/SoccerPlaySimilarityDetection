# Sequence Similarity - Quick Start

## What It Does

Finds similar **n-consecutive frame sequences** between matches.

Example: Detects when frames [3,4,5] in Match A are similar to frames [10,11,12] in Match B.

## Run It

```bash
# 1. Generate signatures (if not done)
python run_cross_match_pipeline.py

# 2. Find sequence similarities
python run_sequence_pipeline.py

# 3. Start API server
cd api
python server_sequence.py

# 4. Start UI (new terminal)
cd ui
npm start
```

## Configure

Edit `src/08_sequence_similarity.py`:

```python
sequence_length = 3          # How many consecutive frames (3 = 3 seconds)
top_k = 5                    # Top-k similar sequences per query
stride = 1                   # Sliding window step (1 = every second)
use_dtw = False              # Use DTW for temporal flexibility
max_distance_threshold = 5.0 # Only keep sequences below this distance
```

## Output

`outputs/sequence_similarities.json` - All similar sequences with:
- Match IDs and time ranges
- Distance scores
- Position data for each frame in sequence

## UI

- Side-by-side sequence comparison
- Frame-by-frame playback with auto-play
- Timeline navigation
- Browse top similar sequences

## Key Difference

| Single Frame | Sequence |
|--------------|----------|
| 1 moment | 3-5+ seconds |
| "Looks similar" | "Plays out similarly" |
| Static formation | Dynamic pattern |

See `SEQUENCE_SIMILARITY.md` for full documentation.
