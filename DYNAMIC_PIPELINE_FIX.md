# Dynamic Pipeline Fix - Complete Summary

## Problem
User uploaded `match_3858.jsonl` and `match_3819.jsonl` but the pipeline failed with a 500 error because:
1. Pipeline scripts were hardcoded to look for `match_3812.jsonl` and `match_3815.jsonl`
2. API was checking for hardcoded filenames
3. Even with dynamic discovery, old files would interfere with new uploads

## Solution Implemented

### 1. Dynamic File Discovery in Pipeline Scripts

**File: `src/01_extract_multi_match.py`**
- **Before**: Hardcoded list of matches
  ```python
  matches = [
      {'id': 3812, 'file': data_path / 'match_3812.jsonl'},
      {'id': 3815, 'file': data_path / 'match_3815.jsonl'}
  ]
  ```
- **After**: Dynamic discovery
  ```python
  match_files = sorted(data_path.glob('match_*.jsonl'))
  for match_file in match_files:
      match_id = int(match_file.stem.split('_')[1])
      matches.append({'id': match_id, 'file': match_file})
  ```

**Files: `src/02_signatures_multi_match.py`, `src/03_cross_match_similarity.py`, `src/08_sequence_similarity_fast.py`**
- Already had dynamic discovery
- No changes needed

### 2. Dynamic File Check in API

**File: `api/server.py` - `/api/run-pipeline` endpoint**
- **Before**: Hardcoded file check
  ```python
  match1_file = data_dir / 'match_3812.jsonl'
  match2_file = data_dir / 'match_3815.jsonl'
  if not match1_file.exists() or not match2_file.exists():
      return error
  ```
- **After**: Dynamic discovery
  ```python
  match_files = sorted(data_dir.glob('match_*.jsonl'))
  if len(match_files) < 2:
      return error
  ```

### 3. Automatic Cleanup on Upload

**File: `api/server.py` - `/api/upload` endpoint**
- **Added**: Cleanup logic before saving new files
  ```python
  # Clean up old match files
  for old_file in data_dir.glob('match_*.jsonl'):
      old_file.unlink()
  
  # Clean up old outputs
  for old_file in outputs_dir.glob('match_*'):
      old_file.unlink()
  for old_file in outputs_dir.glob('*_similarities.json'):
      old_file.unlink()
  ```

## Benefits

1. **Works with any match files**: No longer limited to specific match IDs
2. **Automatic cleanup**: Old data doesn't interfere with new uploads
3. **Fresh comparisons**: Each upload starts with a clean slate
4. **User-friendly**: No manual cleanup required

## Testing

To test the fix:
1. Upload `match_3858.jsonl` and `match_3819.jsonl` via UI
2. API will automatically:
   - Delete old match files (3812, 3815)
   - Delete old outputs
   - Save new files
3. Pipeline will automatically:
   - Discover new files (3819, 3858)
   - Process both matches
   - Generate similarities between them
4. UI will display results for matches 3819 vs 3858

## Files Modified

1. `src/01_extract_multi_match.py` - Dynamic file discovery in extraction script
2. `run_cross_match_pipeline.py` - Dynamic file discovery in wrapper script
3. `api/server.py` - Dynamic file check + automatic cleanup
4. `CROSS_MATCH_SETUP.md` - Documentation
5. `DYNAMIC_PIPELINE_FIX.md` - This summary

## Status

✅ **COMPLETE** - All changes implemented and documented


## Additional Fix: Unicode Encoding Issue

### Problem
Windows console uses cp1252 encoding which doesn't support Unicode emoji characters (✓, ❌, ⚠).
This caused `UnicodeEncodeError` when running the pipeline.

### Solution
Replaced all emoji characters with ASCII-safe alternatives:
- ✓ → `[OK]`
- ❌ → `[ERROR]`
- ⚠ → `[WARNING]`

### Files Modified
1. `run_cross_match_pipeline.py` - Replaced emojis with ASCII
2. `run_sequence_pipeline.py` - Replaced emojis with ASCII
3. `api/server.py` - Replaced emojis with ASCII
4. `src/03_cross_match_similarity.py` - Replaced ↔ with <->
5. `src/08_sequence_similarity.py` - Replaced ↔ with <->
6. `src/08_sequence_similarity_fast.py` - Replaced ↔ with <->

### Status
✅ **COMPLETE** - All Unicode issues resolved, pipeline should now run without encoding errors
