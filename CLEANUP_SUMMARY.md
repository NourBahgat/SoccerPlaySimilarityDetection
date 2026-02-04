# Cleanup Summary

## Files Removed

### Single-Match Pipeline (Redundant)
- ❌ `src/01_extract.py` - Single match extraction
- ❌ `src/02_signatures.py` - Single match signatures
- ❌ `src/03_index.py` - Single match indexing
- ❌ `src/04_query.py` - Single match queries
- ❌ `src/05_analyze.py` - Single match analysis
- ❌ `src/06_generate_all_similarities.py` - Single match similarity generation
- ❌ `src/07_sequence_similarity.py` - Old sequence script
- ❌ `run_pipeline.py` - Single match pipeline runner

### Old UI Components
- ❌ `ui/src/App.js` (old version) - Single match UI
- ❌ `ui/src/components/SimilarityList.js` - Single match list
- ❌ `ui/src/components/SimilarityList.css` - Single match styles
- ❌ `ui/src/SequenceApp.js` - Duplicate sequence app

### Old API & Documentation
- ❌ `api/server.py` (old version) - Single match API
- ❌ `api/server_sequence.py` - Duplicate sequence API
- ❌ `UI_SETUP.md` - Old UI setup docs
- ❌ `USAGE.md` - Old usage docs
- ❌ `viewer.html` - Standalone viewer

## Files Kept & Updated

### Core Pipeline (Cross-Match Only)
- ✅ `src/01_extract_multi_match.py` - Extract & average positions per second
- ✅ `src/02_signatures_multi_match.py` - Compute signatures with shared k-means
- ✅ `src/03_cross_match_similarity.py` - Find cross-match similarities
- ✅ `src/08_sequence_similarity.py` - Find sequence similarities
- ✅ `run_cross_match_pipeline.py` - Main pipeline runner
- ✅ `run_sequence_pipeline.py` - Sequence detection runner

### Unified API & UI
- ✅ `api/server.py` (NEW) - Serves both cross-match and sequence data
- ✅ `ui/src/App.js` (NEW) - Unified UI with mode switcher
- ✅ `ui/src/components/SoccerField.js` - Field visualization
- ✅ `ui/src/components/SequenceViewer.js` - Sequence playback
- ✅ `ui/src/components/SequenceViewer.css` - Sequence styles
- ✅ `ui/src/App.css` - Updated with mode selector styles

### Documentation
- ✅ `README.md` (UPDATED) - Main documentation
- ✅ `SETUP.md` (NEW) - Setup guide
- ✅ `CROSS_MATCH_SETUP.md` - Cross-match details
- ✅ `SEQUENCE_SIMILARITY.md` - Sequence detection guide
- ✅ `SEQUENCE_QUICKSTART.md` - Quick reference

## Architecture Changes

### Before
```
Single Match Pipeline → Single Match API → Single Match UI
Cross-Match Pipeline → Cross-Match API → Cross-Match UI
Sequence Pipeline → Sequence API → Sequence UI
```

### After
```
Cross-Match Pipeline ──┐
                       ├─→ Unified API ──→ Unified UI (Mode Switcher)
Sequence Pipeline ─────┘
```

## Benefits

1. **Simplified Architecture**: One API, one UI, two modes
2. **No Redundancy**: Removed all single-match logic
3. **Cleaner Codebase**: ~15 files removed
4. **Better UX**: Mode switcher instead of separate apps
5. **Easier Maintenance**: Single source of truth

## Usage

```bash
# 1. Run pipelines
python run_cross_match_pipeline.py
python run_sequence_pipeline.py  # Optional

# 2. Start API
cd api && python server.py

# 3. Start UI
cd ui && npm start

# 4. Switch modes in UI
Click "Sequence Mode" or "Single Frame Mode" buttons
```

## API Endpoints

### Cross-Match (Single Frame)
- `GET /api/cross-match` - All similarities
- `GET /api/cross-match/top?n=10` - Top N

### Sequence
- `GET /api/sequences` - All sequences
- `GET /api/sequences/top?n=10` - Top N
- `GET /api/sequences/stats` - Statistics

### Health
- `GET /health` - Health check
