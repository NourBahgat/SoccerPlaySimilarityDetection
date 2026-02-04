"""
Flask API server for cross-match and sequence similarity visualization.
Serves both cross-match similarities and sequence similarities.
Supports file upload and pipeline execution.
"""
import os
import tempfile
from pathlib import Path

# Force Python to use D: drive for temp files (C: drive is full)
TEMP_DIR = Path(__file__).parent.parent / 'temp_uploads'
TEMP_DIR.mkdir(exist_ok=True)
os.environ['TEMP'] = str(TEMP_DIR)
os.environ['TMP'] = str(TEMP_DIR)
tempfile.tempdir = str(TEMP_DIR)

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import subprocess
import sys
import shutil

app = Flask(__name__)
CORS(app)

# Configure Flask to use D: drive for temp files (C: drive is full)
TEMP_DIR = Path(__file__).parent.parent / 'temp_uploads'
TEMP_DIR.mkdir(exist_ok=True)
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024 * 1024  # 2GB max upload
app.config['UPLOAD_FOLDER'] = str(TEMP_DIR)

OUTPUT_PATH = Path('../outputs')
DATA_PATH = Path('../data')
SEQUENCE_FILE = OUTPUT_PATH / 'sequence_similarities.json'
CROSS_MATCH_FILE = OUTPUT_PATH / 'cross_match_similarities.json'

# Ensure directories exist
DATA_PATH.mkdir(exist_ok=True)
OUTPUT_PATH.mkdir(exist_ok=True)

sequence_data = None
cross_match_data = None

def load_sequences():
    global sequence_data
    if sequence_data is None:
        if SEQUENCE_FILE.exists():
            print(f"Loading sequences from: {SEQUENCE_FILE}")
            with open(SEQUENCE_FILE, 'r') as f:
                sequence_data = json.load(f)
            # Debug: Check first ball position
            if sequence_data and len(sequence_data) > 0:
                first_seq = sequence_data[0]
                if 'positions1' in first_seq and len(first_seq['positions1']) > 0:
                    ball_pos = first_seq['positions1'][0][22]
                    print(f"First ball position after loading: {ball_pos}")
        else:
            sequence_data = []
    return sequence_data

def load_cross_match():
    global cross_match_data
    if cross_match_data is None:
        if CROSS_MATCH_FILE.exists():
            with open(CROSS_MATCH_FILE, 'r') as f:
                cross_match_data = json.load(f)
        else:
            cross_match_data = []
    return cross_match_data

def reload_data():
    """Force reload data from files."""
    global sequence_data, cross_match_data
    print("Reloading data - clearing cache...")
    sequence_data = None
    cross_match_data = None
    print("Loading fresh data...")
    load_sequences()
    load_cross_match()
    print("Data reloaded successfully")

@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Upload two match files and run pipeline."""
    try:
        if 'match1' not in request.files or 'match2' not in request.files:
            return jsonify({'error': 'Both match files required'}), 400
        
        match1_file = request.files['match1']
        match2_file = request.files['match2']
        sequence_length = int(request.form.get('sequence_length', 3))
        
        if not match1_file.filename.endswith('.jsonl'):
            return jsonify({'error': 'Match 1 must be .jsonl file'}), 400
        if not match2_file.filename.endswith('.jsonl'):
            return jsonify({'error': 'Match 2 must be .jsonl file'}), 400
        
        # Get project root and ensure data directory exists
        project_root = Path(__file__).parent.parent.absolute()
        data_dir = project_root / 'data'
        data_dir.mkdir(exist_ok=True)
        
        # Clean up old match files and outputs to ensure fresh comparison
        print("\nCleaning up old data...")
        for old_file in data_dir.glob('match_*.jsonl'):
            print(f"  Removing: {old_file.name}")
            old_file.unlink()
        
        outputs_dir = project_root / 'outputs'
        if outputs_dir.exists():
            for old_file in outputs_dir.glob('match_*'):
                print(f"  Removing: {old_file.name}")
                old_file.unlink()
            for old_file in outputs_dir.glob('*_similarities.json'):
                print(f"  Removing: {old_file.name}")
                old_file.unlink()
        
        print("[OK] Cleanup complete")
        
        # Extract match IDs from filenames or use defaults
        # Expected format: match_10504.jsonl or 10504.jsonl (supports any number of digits)
        import re
        
        match1_id = None
        match2_id = None
        
        # Try to extract match ID from filename (supports 3-5+ digits)
        match1_match = re.search(r'(\d{3,})', match1_file.filename)
        match2_match = re.search(r'(\d{3,})', match2_file.filename)
        
        if match1_match:
            match1_id = match1_match.group(1)
        if match2_match:
            match2_id = match2_match.group(1)
        
        # If no match ID found, use defaults
        if not match1_id:
            match1_id = '3812'
        if not match2_id:
            match2_id = '3815'
        
        # Save files with extracted match IDs - stream directly to avoid temp files
        match1_path = data_dir / f'match_{match1_id}.jsonl'
        match2_path = data_dir / f'match_{match2_id}.jsonl'
        
        print(f"\nSaving uploaded files:")
        print(f"  Original: {match1_file.filename} → {match1_path.name}")
        print(f"  Original: {match2_file.filename} → {match2_path.name}")
        
        # Stream files directly to destination to avoid temp space issues
        with open(match1_path, 'wb') as f:
            match1_file.save(f)
        with open(match2_path, 'wb') as f:
            match2_file.save(f)
        
        print(f"[OK] Files saved successfully")
        print(f"  Match {match1_id} size: {match1_path.stat().st_size / 1024 / 1024:.2f} MB")
        print(f"  Match {match2_id} size: {match2_path.stat().st_size / 1024 / 1024:.2f} MB")
        
        return jsonify({
            'success': True,
            'message': 'Files uploaded successfully',
            'match1_id': match1_id,
            'match2_id': match2_id,
            'match1': str(match1_path),
            'match2': str(match2_path),
            'match1_size_mb': round(match1_path.stat().st_size / 1024 / 1024, 2),
            'match2_size_mb': round(match2_path.stat().st_size / 1024 / 1024, 2)
        })
    
    except Exception as e:
        import traceback
        print(f"\n[ERROR] Upload error:")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/api/run-pipeline', methods=['POST'])
def run_pipeline():
    """Run the similarity detection pipeline."""
    try:
        data = request.json or {}
        sequence_length = data.get('sequence_length', 3)
        
        # Get the project root directory
        project_root = Path(__file__).parent.parent.absolute()
        
        print(f"\n{'='*60}")
        print(f"Pipeline Configuration")
        print(f"{'='*60}")
        print(f"Project root: {project_root}")
        print(f"Sequence length: {sequence_length}")
        print(f"Python executable: {sys.executable}")
        
        # Check if any match files exist (dynamic discovery)
        data_dir = project_root / 'data'
        match_files = sorted(data_dir.glob('match_*.jsonl'))
        
        print(f"\nData files found:")
        for match_file in match_files:
            print(f"  {match_file.name}")
        
        if len(match_files) < 2:
            return jsonify({
                'error': 'Not enough match files found',
                'details': f'Need at least 2 match files in data/ folder. Found {len(match_files)}'
            }), 400
        
        # Update sequence length in the script
        try:
            script_path = project_root / 'src' / '08_sequence_similarity_fast.py'
            print(f"\nUpdating sequence length in: {script_path}")
            
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Replace sequence_length value
            import re
            content = re.sub(
                r'sequence_length = \d+',
                f'sequence_length = {sequence_length}',
                content
            )
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"[OK] Sequence length updated to {sequence_length}")
        except Exception as e:
            print(f"[WARNING] Could not update sequence length: {e}")
        
        print(f"\n{'='*60}")
        print("Running Cross-Match Pipeline...")
        print(f"{'='*60}")
        
        # Run cross-match pipeline
        cross_match_script = project_root / 'run_cross_match_pipeline.py'
        print(f"Script: {cross_match_script}")
        print(f"Exists: {cross_match_script.exists()}")
        
        if not cross_match_script.exists():
            return jsonify({
                'error': 'Pipeline script not found',
                'details': f'run_cross_match_pipeline.py not found at {cross_match_script}'
            }), 500
        
        result1 = subprocess.run(
            [sys.executable, str(cross_match_script)],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=600
        )
        
        print("\n--- Cross-Match Output ---")
        if result1.stdout:
            print(result1.stdout[-1000:])  # Last 1000 chars
        if result1.stderr:
            print("\n--- Errors ---")
            print(result1.stderr[-1000:])
        print(f"\nReturn code: {result1.returncode}")
        
        if result1.returncode != 0:
            error_msg = result1.stderr or result1.stdout or "Unknown error"
            return jsonify({
                'error': 'Cross-match pipeline failed',
                'details': error_msg[-2000:],  # Last 2000 chars
                'returncode': result1.returncode
            }), 500
        
        print(f"\n{'='*60}")
        print("Running Sequence Pipeline...")
        print(f"{'='*60}")
        
        # Run sequence pipeline
        sequence_script = project_root / 'run_sequence_pipeline.py'
        print(f"Script: {sequence_script}")
        print(f"Exists: {sequence_script.exists()}")
        
        if not sequence_script.exists():
            return jsonify({
                'error': 'Pipeline script not found',
                'details': f'run_sequence_pipeline.py not found at {sequence_script}'
            }), 500
        
        result2 = subprocess.run(
            [sys.executable, str(sequence_script)],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=600
        )
        
        print("\n--- Sequence Output ---")
        if result2.stdout:
            print(result2.stdout[-1000:])
        if result2.stderr:
            print("\n--- Errors ---")
            print(result2.stderr[-1000:])
        print(f"\nReturn code: {result2.returncode}")
        
        if result2.returncode != 0:
            error_msg = result2.stderr or result2.stdout or "Unknown error"
            return jsonify({
                'error': 'Sequence pipeline failed',
                'details': error_msg[-2000:],
                'returncode': result2.returncode
            }), 500
        
        # Reload data
        print("\nReloading data...")
        reload_data()
        
        print(f"\n{'='*60}")
        print("Pipeline Completed Successfully!")
        print(f"{'='*60}")
        print(f"Cross-match results: {len(cross_match_data)}")
        print(f"Sequence results: {len(sequence_data)}")
        
        return jsonify({
            'success': True,
            'message': 'Pipeline completed successfully',
            'cross_match_count': len(cross_match_data),
            'sequence_count': len(sequence_data)
        })
    
    except subprocess.TimeoutExpired:
        print("\n[ERROR] Pipeline timeout!")
        return jsonify({'error': 'Pipeline timeout (10 minutes)'}), 500
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"\n[ERROR] Exception occurred:")
        print(error_trace)
        return jsonify({
            'error': str(e),
            'traceback': error_trace
        }), 500

@app.route('/api/sequences', methods=['GET'])
def get_all_sequences():
    data = load_sequences()
    max_distance = request.args.get('max_distance', type=float)
    limit = request.args.get('limit', type=int)
    
    filtered = data
    if max_distance:
        filtered = [s for s in filtered if s['distance'] <= max_distance]
    if limit:
        filtered = filtered[:limit]
    
    return jsonify({'total': len(filtered), 'sequences': filtered})

@app.route('/api/sequences/stats', methods=['GET'])
def get_stats():
    data = load_sequences()
    if not data:
        return jsonify({'error': 'No data'}), 404
    
    distances = [s['distance'] for s in data]
    matches = set()
    for s in data:
        matches.add(s['match1_id'])
        matches.add(s['match2_id'])
    
    return jsonify({
        'total_sequences': len(data),
        'matches': sorted(list(matches)),
        'distance': {
            'min': min(distances),
            'max': max(distances),
            'avg': sum(distances) / len(distances)
        }
    })

@app.route('/api/sequences/top', methods=['GET'])
def get_top_sequences():
    data = load_sequences()
    n = request.args.get('n', type=int, default=10)
    sorted_data = sorted(data, key=lambda x: x['distance'])
    return jsonify({'count': len(sorted_data[:n]), 'sequences': sorted_data[:n]})

@app.route('/api/cross-match', methods=['GET'])
def get_cross_match():
    data = load_cross_match()
    limit = request.args.get('limit', type=int)
    if limit:
        data = data[:limit]
    return jsonify({'total': len(data), 'similarities': data})

@app.route('/api/cross-match/top', methods=['GET'])
def get_top_cross_match():
    data = load_cross_match()
    n = request.args.get('n', type=int, default=10)
    sorted_data = sorted(data, key=lambda x: x['distance'])
    return jsonify({'count': len(sorted_data[:n]), 'similarities': sorted_data[:n]})

@app.route('/api/test-pipeline', methods=['GET'])
def test_pipeline():
    """Test if pipeline scripts exist and are accessible."""
    try:
        project_root = Path(__file__).parent.parent.absolute()
        
        checks = {
            'project_root': str(project_root),
            'cross_match_script': (project_root / 'run_cross_match_pipeline.py').exists(),
            'sequence_script': (project_root / 'run_sequence_pipeline.py').exists(),
            'data_dir': (project_root / 'data').exists(),
            'outputs_dir': (project_root / 'outputs').exists(),
            'match_files': []
        }
        
        data_dir = project_root / 'data'
        if data_dir.exists():
            checks['match_files'] = [f.name for f in data_dir.glob('*.jsonl')]
        
        return jsonify(checks)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    print("Loading data...")
    load_sequences()
    load_cross_match()
    print(f"Loaded {len(sequence_data)} sequences")
    print(f"Loaded {len(cross_match_data)} cross-match similarities")
    print("\nStarting server on http://localhost:5000")
    app.run(debug=True, port=5000)
