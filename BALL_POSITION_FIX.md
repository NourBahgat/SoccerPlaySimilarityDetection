# Ball Position Fix for Sequence Similarity

## Problem
Ball positions were showing as `[0, 0]` in sequence similarity mode instead of actual positions.

## Root Cause
The `positions` array in the H5 file is filtered to only contain valid frames (those with 23 players), so it's indexed 0 to N-1. The code was incorrectly trying to use `seconds` (actual timestamp values like 5842) to index into this filtered array, causing:
- IndexError: index out of bounds
- Or incorrect positions showing as [0, 0]

## Solution
Changed the code to use `start_idx` from metadata, which correctly indexes into the filtered positions array.

### Before (incorrect):
```python
positions1 = [match1['positions'][int(sec)].tolist() for sec in meta1['seconds']]
```

### After (correct):
```python
start_idx1 = meta1['start_idx']
positions1 = [match1['positions'][start_idx1 + k].tolist() for k in range(sequence_length)]
```

## Files Modified
- `src/08_sequence_similarity.py` (line ~207-214)
- `src/08_sequence_similarity_fast.py` (line ~180-184)

## How to Apply the Fix

### Step 1: Re-run the Sequence Pipeline
The fix has been applied to the code. Now you need to regenerate the JSON file with correct ball positions:

```bash
python run_sequence_pipeline.py
```

Or use the UI:
1. Upload your match files
2. Click "Run Pipeline"
3. Wait for completion

### Step 2: Verify the Fix
The pipeline should now complete successfully without IndexError. Check the console output for:
```
[OK] Pipeline completed successfully!
```

### Step 3: Restart API Server (if running separately)
If you're running the API server separately (not through the UI), restart it:
```bash
cd api
# Stop the server (Ctrl+C)
python server.py
```

The API will automatically reload the new data with correct ball positions.

### Step 4: Test in UI
1. Reload the UI in your browser
2. Click on a sequence similarity result
3. The ball should now appear at the correct position on the field (not at center)

## Verification
You can verify the fix worked by checking:

1. **JSON file has correct positions**:
```bash
python -c "import json; data = json.load(open('outputs/sequence_similarities.json')); print('Ball pos:', data[0]['positions1'][0][22])"
```
Should show non-zero values like `[-2.027, 6.644]`

2. **API serves correct positions**:
```bash
python test_api_ball_position.py
```
Should show the same non-zero ball positions

3. **UI displays correct positions**:
- Open browser console (F12)
- Look for "Ball position received:" logs
- Should show non-zero values, not `[0, 0]`

## Status
✅ Code fixed in both files
⏳ Waiting for pipeline to be re-run with fixed code
⏳ Waiting for API server reload
⏳ Waiting for UI verification

## Next Steps
1. Run the pipeline again (it will now work without errors)
2. The JSON file will be regenerated with correct ball positions
3. The UI will display balls at their actual positions
