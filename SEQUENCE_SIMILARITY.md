# Sequence Similarity Detection

## Overview

Detects similar **n-consecutive frame sequences** between matches. Instead of comparing individual moments, this finds when a series of frames (e.g., 3-5 seconds) follow a similar tactical pattern.

## Example

Find if frames [3,4,5] in Match 3812 are similar to frames [6,7,8] in Match 3815, keeping the sequence order intact.

## Quick Start

### 1. Prerequisites

First run the cross-match pipeline to generate signatures:

```bash
python run_cross_match_pipeline.py
```

This creates:
- `outputs/match_*_seconds.h5` - Position data
- `outputs/match_*_signatures.npz` - Feature vectors

### 2. Run Sequence Detection

```bash
python run_sequence_pipeline.py
```

Or run directly:

```bash
python src/08_sequence_similarity.py
```

### 3. Start UI

Terminal 1 - API Server:
```bash
cd api
python server_sequence.py
```

Terminal 2 - React UI:
```bash
cd ui
npm start
```

Then edit `ui/src/index.js` to import `SequenceApp` instead of `App`:

```javascript
import SequenceApp from './SequenceApp';
root.render(<SequenceApp />);
```

## Configuration

Edit `src/08_sequence_similarity.py` to customize:

```python
sequence_length = 3          # Number of consecutive frames (default: 3)
top_k = 5                    # Top-k similar sequences per query (default: 5)
stride = 1                   # Sliding window stride (default: 1)
use_dtw = False              # Use DTW or simple average (default: False)
max_distance_threshold = 5.0 # Max distance to keep (default: 5.0)
```

### Parameters Explained

**sequence_length**: How many consecutive frames to compare
- `3` = 3-second sequences
- `5` = 5-second sequences
- Higher = longer tactical patterns

**top_k**: How many similar sequences to find for each query
- `5` = Find 5 most similar sequences
- `10` = Find 10 most similar sequences

**stride**: Step size for sliding window
- `1` = Check every second (overlapping sequences)
- `2` = Check every 2 seconds (less overlap)
- Higher = faster but may miss patterns

**use_dtw**: Distance calculation method
- `False` = Average Euclidean distance (faster, strict alignment)
- `True` = Dynamic Time Warping (slower, allows temporal variation)

**max_distance_threshold**: Filter out dissimilar sequences
- `5.0` = Keep sequences with distance < 5.0
- Lower = only very similar sequences
- Higher = more results

## Distance Methods

### Average Euclidean (default)
- Compares frame-by-frame in strict order
- Fast computation
- Best for exact sequence matching
- Formula: `avg(distance(frame1[i], frame2[i]) for i in range(n))`

### Dynamic Time Warping (DTW)
- Allows slight temporal variations
- Slower computation
- Best for sequences with timing differences
- Can match sequences of different lengths

## Output Format

`outputs/sequence_similarities.json`:

```json
{
  "id": "3812_seq0_3815_seq5",
  "match1_id": 3812,
  "match1_start_second": 10,
  "match1_end_second": 12,
  "match1_start_time": "00:10",
  "match1_end_time": "00:12",
  "match1_seconds": [10, 11, 12],
  "match2_id": 3815,
  "match2_start_second": 25,
  "match2_end_second": 27,
  "match2_start_time": "00:25",
  "match2_end_time": "00:27",
  "match2_seconds": [25, 26, 27],
  "sequence_length": 3,
  "distance": 1.2345,
  "rank": 1,
  "positions1": [[[x,y], ...], [[x,y], ...], [[x,y], ...]],
  "positions2": [[[x,y], ...], [[x,y], ...], [[x,y], ...]]
}
```

## UI Features

### Sequence Viewer
- **Side-by-side comparison** of sequences
- **Frame-by-frame playback** with auto-play
- **Timeline navigation** - click dots to jump to frame
- **Time range display** - shows start/end times
- **Distance badge** - average distance across sequence

### Controls
- **Play/Pause**: Auto-play through sequence frames
- **Prev/Next Frame**: Manual frame navigation
- **Timeline dots**: Click to jump to specific frame
- **Sequence list**: Browse all similar sequences

## Use Cases

### 1. Tactical Pattern Detection
Find when teams execute similar multi-step plays:
- Build-up sequences (3-5 seconds)
- Counter-attack patterns
- Pressing sequences

### 2. Set Piece Analysis
Compare set piece executions:
- Corner kick routines
- Free kick formations
- Throw-in patterns

### 3. Transition Analysis
Identify similar transition moments:
- Defense → Attack transitions
- Attack → Defense transitions
- Ball recovery sequences

### 4. Formation Changes
Detect when teams shift formations:
- 4-4-2 → 4-3-3 transitions
- Defensive → Offensive shapes
- Player rotation patterns

## Performance

- **Processing time**: ~5-10 minutes for 6000 seconds per match
- **Sequence generation**: ~1-2 minutes for 6000 sequences
- **Output size**: ~50-200 MB depending on top_k
- **UI rendering**: Smooth 60fps playback

## Comparison: Single Frame vs Sequence

| Feature | Single Frame | Sequence |
|---------|-------------|----------|
| What it finds | Similar moments | Similar patterns |
| Time span | 1 second | 3-5+ seconds |
| Use case | Static formations | Dynamic plays |
| Distance | Point-to-point | Average across frames |
| Output size | Smaller | Larger |
| Insight | "Looks similar" | "Plays out similarly" |

## Example Results

```
Top 10 most similar sequences:

1. Match 3812 [00:45-00:47] ↔ Match 3815 [01:20-01:22]: distance = 0.8234
   → Both teams executing similar build-up from defense

2. Match 3812 [12:30-12:32] ↔ Match 3815 [08:15-08:17]: distance = 1.1245
   → Similar counter-attack patterns

3. Match 3812 [25:10-25:12] ↔ Match 3815 [22:05-22:07]: distance = 1.3456
   → Comparable pressing sequences
```

## Troubleshooting

### "Need at least 2 matches"
Run `python run_cross_match_pipeline.py` first to generate signature files.

### "File not found: sequence_similarities.json"
Run `python src/08_sequence_similarity.py` to generate the file.

### "Too many sequences, slow UI"
Reduce `top_k` or increase `max_distance_threshold` in the script.

### "Sequences don't look similar"
- Decrease `max_distance_threshold` to filter better
- Increase `sequence_length` for longer patterns
- Try `use_dtw=True` for temporal flexibility

## Advanced Usage

### Compare Multiple Match Pairs

Edit `src/08_sequence_similarity.py`:

```python
match_pairs = [
    (3812, 3815),
    (3812, 3820),
    (3815, 3820)
]

for match1_id, match2_id in match_pairs:
    similarities = find_sequence_similarities(match1_id, match2_id, ...)
    # Save with unique filename
```

### Variable Sequence Lengths

Find sequences of different lengths:

```python
for seq_len in [3, 5, 7]:
    similarities = find_sequence_similarities(
        match1_id, match2_id,
        sequence_length=seq_len,
        ...
    )
```

### Custom Distance Weighting

Modify the signature weights in `src/02_signatures_multi_match.py` to emphasize different features before running sequence detection.


## Bug Fixes

### Ball Position Always at (0,0) - FIXED

**Issue**: In sequence similarity mode, ball positions were always displayed at the center of the field (0,0) instead of actual positions.

**Root Cause**: The positions array is filtered to only contain valid frames (those with 23 players), so it's indexed 0 to N-1. However, the code was trying to use `seconds` (actual timestamp values like 5842) or `valid_indices` (indices into the original unfiltered data) to index into this filtered array, causing out-of-bounds errors or incorrect positions.

**Fix Applied**: Changed both `src/08_sequence_similarity.py` and `src/08_sequence_similarity_fast.py` to use the `start_idx` from metadata, which correctly indexes into the filtered positions array:

```python
# BEFORE (incorrect - causes IndexError or wrong positions)
positions1 = [match1['positions'][int(sec)].tolist() for sec in meta1['seconds']]

# AFTER (correct - uses array index)
start_idx1 = meta1['start_idx']
positions1 = [match1['positions'][start_idx1 + k].tolist() for k in range(sequence_length)]
```

**To Apply Fix**:
1. Re-run the sequence pipeline: `python run_sequence_pipeline.py`
2. Restart the API server
3. Reload the UI - ball positions should now be correct

**Files Modified**:
- `src/08_sequence_similarity.py` (line ~207-214)
- `src/08_sequence_similarity_fast.py` (line ~180)
