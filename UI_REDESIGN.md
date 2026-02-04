# UI Redesign - FIFA Green Theme

## Overview

Complete redesign of the Match Similarity Detection UI with file upload, automatic pipeline execution, and professional FIFA-themed styling.

## New Features

### 1. File Upload System
- **Upload two match JSONL files** directly from the UI
- **Configure sequence length** (2-10 frames)
- **Automatic pipeline execution** after upload
- **Progress indicator** during processing

### 2. Automatic Pipeline
- Runs cross-match pipeline automatically
- Runs sequence pipeline with custom sequence length
- Reloads data when complete
- Shows processing status with estimated time

### 3. Redesigned Layout
- **Left Panel**: Main viewer with mode selector
- **Right Panel**: Clickable result cards
- **Card-based results** instead of list
- **Professional organization**

### 4. FIFA Green Theme
- **Primary Green**: #00A651 (FIFA official green)
- **Dark Green**: #006837
- **Light Green**: #7FD13B
- **Accent Green**: #B8E986
- **Dark Background**: #0A1612
- **Card Background**: #132620

### 5. Improved UX
- No emojis (professional look)
- Clear visual hierarchy
- Smooth transitions
- Responsive design
- Better readability

## Color Palette

```css
--primary-green: #00A651    /* FIFA official green */
--dark-green: #006837       /* Darker shade */
--light-green: #7FD13B      /* Bright accent */
--accent-green: #B8E986     /* Light accent */
--bg-dark: #0A1612          /* Main background */
--bg-card: #132620          /* Card background */
--bg-hover: #1A3328         /* Hover state */
--text-primary: #FFFFFF     /* Primary text */
--text-secondary: #B8E986   /* Secondary text */
--text-muted: #7A9B88       /* Muted text */
--border-color: #2A4A3A     /* Borders */
```

## Soccer Field Colors

- **Field**: #1A5632 (darker green)
- **Lines**: #7FD13B (light green, 80% opacity)
- **Home Team**: #00A8E8 (blue)
- **Away Team**: #E63946 (red)
- **Ball**: #FFDD00 (yellow/gold)

## API Endpoints

### New Endpoints

**POST /api/upload**
- Upload two match JSONL files
- Parameters: match1, match2, sequence_length
- Returns: success status

**POST /api/run-pipeline**
- Run similarity detection pipeline
- Parameters: sequence_length
- Returns: result counts

### Existing Endpoints

- GET /api/sequences/top?n=50
- GET /api/cross-match/top?n=50
- GET /api/sequences/stats
- GET /health

## User Flow

### 1. Upload Phase

```
┌─────────────────────────────┐
│   Upload Match Data         │
│                             │
│  [Select Match 1 JSONL]     │
│  [Select Match 2 JSONL]     │
│  [Sequence Length: 3]       │
│                             │
│  [Upload and Analyze]       │
└─────────────────────────────┘
```

### 2. Processing Phase

```
┌─────────────────────────────┐
│   Processing...             │
│                             │
│   ⟳ Running pipeline...     │
│   This may take 5-10 min    │
└─────────────────────────────┘
```

### 3. Results Phase

```
┌──────────────────┬──────────┐
│  Main Viewer     │ Results  │
│                  │          │
│  [Sequence Mode] │ #1 Card  │
│  [Single Frame]  │ #2 Card  │
│                  │ #3 Card  │
│  ┌────────────┐  │ #4 Card  │
│  │   Field    │  │ #5 Card  │
│  │   View     │  │ ...      │
│  └────────────┘  │          │
└──────────────────┴──────────┘
```

## Component Structure

```
App.js
├── Upload Section (initial)
│   ├── File inputs
│   ├── Sequence length input
│   └── Upload button
│
└── Main Layout (after upload)
    ├── Left Panel
    │   ├── Mode Selector
    │   └── Viewer Container
    │       ├── SequenceViewer (sequence mode)
    │       └── Comparison View (single frame mode)
    │
    └── Right Panel
        ├── Results Header
        └── Results Grid
            └── Result Cards (clickable)
```

## Installation

### Backend Dependencies

Add to `api/requirements.txt`:
```
flask
flask-cors
```

### Frontend

No new dependencies needed.

## Usage

### 1. Start API Server

```bash
cd api
python server.py
```

### 2. Start React UI

```bash
cd ui
npm start
```

### 3. Upload Files

1. Open http://localhost:3000
2. Select two match JSONL files
3. Set sequence length (default: 3)
4. Click "Upload and Analyze"
5. Wait 5-10 minutes for processing
6. View results!

## Features Comparison

| Feature | Old UI | New UI |
|---------|--------|--------|
| File Upload | ❌ Manual | ✅ Built-in |
| Pipeline | ❌ Manual | ✅ Automatic |
| Theme | Blue/Purple | ✅ FIFA Green |
| Layout | List-based | ✅ Card-based |
| Emojis | ⚽ Yes | ❌ Professional |
| Organization | Basic | ✅ Structured |
| Responsiveness | Limited | ✅ Full |

## Customization

### Change Sequence Length

In the UI, adjust the input field (2-10 frames).

### Change Number of Results

Edit `App.js`:
```javascript
axios.get(`${API_URL}/sequences/top?n=100`) // Change from 50 to 100
```

### Change Colors

Edit `App.css` CSS variables:
```css
:root {
  --primary-green: #YOUR_COLOR;
  --dark-green: #YOUR_COLOR;
  /* ... */
}
```

## Performance

- **Upload**: < 1 second
- **Pipeline**: 5-10 minutes (depends on file size)
- **UI Rendering**: 60fps
- **Card Interactions**: Smooth transitions

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Responsive Breakpoints

- **Desktop**: > 1200px (side-by-side layout)
- **Tablet**: 768px - 1200px (stacked layout)
- **Mobile**: < 768px (single column)

## Accessibility

- Semantic HTML
- ARIA labels
- Keyboard navigation
- High contrast ratios
- Focus indicators

## Future Enhancements

- [ ] Drag & drop file upload
- [ ] Progress bar for pipeline
- [ ] Export results to CSV
- [ ] Save/load configurations
- [ ] Multiple match comparison
- [ ] Advanced filtering options
- [ ] Heatmap visualization
- [ ] Animation playback
