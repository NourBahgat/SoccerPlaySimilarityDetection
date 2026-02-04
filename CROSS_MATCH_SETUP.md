# Cross-Match Pipeline Dynamic File Discovery

## Problem
The pipeline scripts were hardcoded to use `match_3812.jsonl` and `match_3815.jsonl`, causing failures when users uploaded different match files (e.g., `match_3858.jsonl` and `match_3819.jsonl`).

## Solution
Modified all pipeline scripts to dynamically discover and process any `match_*.jsonl` files in the `data/` folder:

### Changes Made

1. **src/01_extract_multi_match.py** ✅ FIXED
   - Scans `data/` folder for all `match_*.jsonl` files
   - Extracts match IDs from filenames automatically
   - Processes all discovered matches
   - **Change**: Replaced hardcoded match list with dynamic file discovery using `glob('match_*.jsonl')`

2. **src/02_signatures_multi_match.py** ✅ Already Dynamic
   - Already had dynamic discovery (finds all `match_*_seconds.h5` files)
   - No changes needed

3. **src/03_cross_match_similarity.py** ✅ Already Dynamic
   - Already had dynamic discovery (finds all `match_*_signatures.npz` files)
   - Compares first two matches found
   - No changes needed

4. **src/08_sequence_similarity_fast.py** ✅ Already Dynamic
   - Already had dynamic discovery (finds all `match_*_signatures.npz` files)
   - Compares first two matches found
   - No changes needed

5. **api/server.py** ✅ FIXED
   - Replaced hardcoded file check for `match_3812.jsonl` and `match_3815.jsonl`
   - Now uses dynamic discovery: `glob('match_*.jsonl')`
   - Checks for at least 2 match files (any IDs)
   - **Added cleanup**: Automatically deletes old match files and outputs before uploading new ones
   - This ensures the pipeline always compares the newly uploaded files

## How It Works

1. User uploads any two match files via UI (e.g., `match_3858.jsonl`, `match_3819.jsonl`)
2. API automatically cleans up:
   - All old `match_*.jsonl` files in `data/`
   - All old `match_*` files in `outputs/`
   - All old `*_similarities.json` files in `outputs/`
3. New files are saved to `data/` folder with proper naming
4. Pipeline scripts automatically discover and process the new match files
5. Sequence similarities are generated between the two uploaded matches

## Example Workflow
```bash
# User uploads match_3858.jsonl and match_3819.jsonl

# API automatically:
# 1. Deletes old match_3812.jsonl, match_3815.jsonl (if they exist)
# 2. Deletes old outputs (match_*_seconds.h5, match_*_signatures.npz, etc.)
# 3. Saves new files as:
#      data/match_3858.jsonl
#      data/match_3819.jsonl

# Pipeline automatically:
# 1. Finds all match_*.jsonl files in data/
# 2. Extracts IDs: [3819, 3858]
# 3. Processes both matches
# 4. Generates similarities between: 3819 vs 3858
```

## How It Works

1. User uploads any two match files via UI (e.g., `match_3858.jsonl`, `match_3819.jsonl`)
2. Files are saved to `data/` folder with proper naming
3. Pipeline automatically discovers and processes all match files in `data/`
4. No hardcoded match IDs needed

## Example
```bash
# Upload match_3858.jsonl and match_3819.jsonl
# Pipeline will automatically:
# 1. Find both files in data/
# 2. Extract IDs: 3858, 3819
# 3. Process both matches
# 4. Generate cross-match similarities between them
```

## Benefits
- Works with any match files
- No code changes needed when adding new matches
- Flexible and scalable
- User-friendly upload workflow
