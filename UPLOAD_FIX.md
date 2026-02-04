# Upload Feature Fix

## Changes Made

### 1. Fixed File Upload
- Files are now saved with correct naming convention: `match_3812.jsonl` and `match_3815.jsonl`
- Files are saved in the `data/` directory that the pipeline expects
- Added file size logging for debugging
- Better error handling with traceback

### 2. Updated Upload Page Styling
- **Removed green header background** on upload page
- **Increased title size** to 48px (from 36px)
- Made subtitle larger (18px from 16px)
- Added more padding for better spacing
- Upload page now has cleaner, more minimal look

### 3. Added Skip Button
- "Skip Upload (Use Existing Data)" button
- Allows testing with existing data
- Useful for development and when data is already processed

## How It Works

### Upload Flow

1. **User selects two .jsonl files**
2. **Files are uploaded** to `/api/upload`
3. **Server saves files** as:
   - `data/match_3812.jsonl` (Match 1)
   - `data/match_3815.jsonl` (Match 2)
4. **Pipeline runs** using these files
5. **Results are loaded** and displayed

### File Naming Convention

The pipeline expects specific file names:
- Match 1: `match_3812.jsonl`
- Match 2: `match_3815.jsonl`

These are hardcoded in the pipeline scripts, so we save uploaded files with these exact names.

## Usage

### Option 1: Upload New Files

1. Open http://localhost:3000
2. Select Match 1 JSONL file
3. Select Match 2 JSONL file
4. Set sequence length (default: 3)
5. Click "Upload and Analyze"
6. Wait 5-10 minutes
7. View results!

### Option 2: Use Existing Data

1. Open http://localhost:3000
2. Click "Skip Upload (Use Existing Data)"
3. View results immediately!

## Styling Changes

### Before (Upload Page)
```css
/* Green header background */
background: linear-gradient(135deg, #006837 0%, #00A651 100%);
font-size: 36px;
```

### After (Upload Page)
```css
/* No background, larger title */
background: transparent;
font-size: 48px;
color: #7FD13B;
```

### Results Page (Unchanged)
```css
/* Still has green header */
background: linear-gradient(135deg, #006837 0%, #00A651 100%);
font-size: 36px;
```

## API Endpoint Updates

### POST /api/upload

**Request:**
```javascript
FormData {
  match1: File,
  match2: File,
  sequence_length: 3
}
```

**Response:**
```json
{
  "success": true,
  "message": "Files uploaded successfully",
  "match1": "D:\\path\\to\\data\\match_3812.jsonl",
  "match2": "D:\\path\\to\\data\\match_3815.jsonl",
  "match1_size_mb": 45.2,
  "match2_size_mb": 47.8
}
```

## Testing

### Test Upload
```bash
# 1. Start API
cd api
python server.py

# 2. Start UI
cd ui
npm start

# 3. Open browser
# http://localhost:3000

# 4. Upload two .jsonl files
# 5. Check API terminal for logs
```

### Test Skip Button
```bash
# Same as above, but click "Skip Upload" button
# Should load existing data immediately
```

## Troubleshooting

### "Files not found" error
- Check `data/` directory exists
- Check files were saved correctly
- Look at API terminal logs

### "Pipeline failed" error
- Check API terminal for detailed error
- Verify files are valid JSONL format
- Check file sizes (very large files may timeout)

### Upload page looks wrong
- Clear browser cache
- Hard refresh (Ctrl+Shift+R)
- Check CSS loaded correctly

## File Structure

```
project/
├── data/
│   ├── match_3812.jsonl  ← Uploaded files saved here
│   └── match_3815.jsonl
├── api/
│   └── server.py         ← Upload endpoint
└── ui/
    └── src/
        ├── App.js        ← Upload UI
        └── App.css       ← Styling
```

## Next Steps

- Test with real match files
- Add progress bar for upload
- Add file validation
- Support custom match IDs
- Add drag & drop upload
