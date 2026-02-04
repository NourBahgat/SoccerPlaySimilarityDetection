# Match ID Extraction from Filenames

## Overview

The system now automatically extracts match IDs from uploaded filenames and saves files accordingly. This means you can upload any match and it will be preserved with its correct ID.

## How It Works

### Filename Pattern Recognition

The system looks for a **4-digit number** in the filename:

```
match_3814.jsonl  → Match ID: 3814
3814.jsonl        → Match ID: 3814
game_3814.jsonl   → Match ID: 3814
3814_final.jsonl  → Match ID: 3814
```

### Fallback Behavior

If no 4-digit number is found, it uses defaults:
- Match 1 → `3812`
- Match 2 → `3815`

## Examples

### Example 1: Standard Format
```
Upload: match_3814.jsonl
Saved as: data/match_3814.jsonl
Match ID: 3814
```

### Example 2: Simple Format
```
Upload: 3820.jsonl
Saved as: data/match_3820.jsonl
Match ID: 3820
```

### Example 3: Custom Format
```
Upload: champions_league_3825.jsonl
Saved as: data/match_3825.jsonl
Match ID: 3825
```

### Example 4: No Match ID
```
Upload: my_match.jsonl
Saved as: data/match_3812.jsonl
Match ID: 3812 (default)
```

## File Persistence

### What Happens to Uploaded Files?

1. **Files are saved** in the `data/` folder
2. **Files persist** until overwritten
3. **Same match ID** = file is overwritten
4. **Different match ID** = new file is created

### Example Scenario

```bash
# Upload 1
match_3814.jsonl → data/match_3814.jsonl ✓
match_3815.jsonl → data/match_3815.jsonl ✓

# Upload 2 (different matches)
match_3820.jsonl → data/match_3820.jsonl ✓
match_3825.jsonl → data/match_3825.jsonl ✓

# Upload 3 (same match ID as Upload 1)
match_3814.jsonl → data/match_3814.jsonl ⚠ (overwrites)
match_3830.jsonl → data/match_3830.jsonl ✓

# Result in data/ folder:
# - match_3814.jsonl (from Upload 3)
# - match_3815.jsonl (from Upload 1)
# - match_3820.jsonl (from Upload 2)
# - match_3825.jsonl (from Upload 2)
# - match_3830.jsonl (from Upload 3)
```

## Pipeline Behavior

### Which Files Does the Pipeline Use?

The pipeline uses **the two most recently uploaded files**:
- The files you just uploaded
- Saved with their extracted match IDs

### Pipeline Scripts

The pipeline scripts automatically detect all `.jsonl` files in the `data/` folder and use the first two found.

## UI Display

### Upload Response

After upload, you'll see:
```
Files uploaded successfully!
Match 3814: 45.2 MB
Match 3820: 47.8 MB
```

### Results Display

In the results panel:
```
Top Similarities
50 results
Matches: 3814 vs 3820
```

## API Response

### POST /api/upload

**Response:**
```json
{
  "success": true,
  "message": "Files uploaded successfully",
  "match1_id": "3814",
  "match2_id": "3820",
  "match1": "D:\\path\\to\\data\\match_3814.jsonl",
  "match2": "D:\\path\\to\\data\\match_3820.jsonl",
  "match1_size_mb": 45.2,
  "match2_size_mb": 47.8
}
```

## Naming Recommendations

### Best Practices

✅ **Good filenames:**
```
match_3814.jsonl
3814.jsonl
game_3814.jsonl
```

❌ **Avoid:**
```
match.jsonl          (no ID)
my_game.jsonl        (no ID)
3814_3815.jsonl      (multiple IDs - uses first one)
```

### Why Use Match IDs?

1. **Traceability**: Know which matches you're comparing
2. **Organization**: Easy to find specific matches
3. **No overwrites**: Different IDs = different files
4. **Clear results**: UI shows which matches were analyzed

## Checking Saved Files

### View Data Folder

```bash
# Windows
dir data

# Linux/Mac
ls -la data/
```

### Expected Output

```
match_3812.jsonl
match_3814.jsonl
match_3815.jsonl
match_3820.jsonl
```

## Troubleshooting

### "Files not found" error

**Cause**: Files weren't saved correctly

**Solution**:
1. Check `data/` folder exists
2. Check API terminal for save confirmation
3. Verify file permissions

### Wrong match IDs extracted

**Cause**: Filename has unexpected format

**Solution**:
1. Rename file to include 4-digit match ID
2. Use format: `match_XXXX.jsonl` or `XXXX.jsonl`
3. Check API terminal to see extracted ID

### Files being overwritten

**Cause**: Same match ID in filename

**Solution**:
1. Use different match IDs for different matches
2. Check existing files before uploading
3. Rename files if needed

## Advanced: Custom Match IDs

If you want to use custom match IDs (not 4 digits), you can modify the regex in `api/server.py`:

```python
# Current (4 digits)
match1_match = re.search(r'(\d{4})', match1_file.filename)

# Custom (any digits)
match1_match = re.search(r'(\d+)', match1_file.filename)

# Custom (specific format)
match1_match = re.search(r'match_(\d+)', match1_file.filename)
```

## Summary

✅ **Files are saved** with extracted match IDs
✅ **Match IDs are preserved** from filenames
✅ **Different matches** create different files
✅ **Same match ID** overwrites existing file
✅ **UI shows** which matches are being compared
✅ **Pipeline uses** the uploaded files correctly
