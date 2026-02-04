"""
Step 1: Data Extraction for Multiple Matches
Load JSONL tracking data, average positions per second, extract for multiple matches.
Output: outputs/match_<id>_seconds.h5 with averaged pos23 per second
"""
import json
import numpy as np
import h5py
from pathlib import Path
from tqdm import tqdm
from collections import defaultdict

def extract_frame_positions(frame_json):
    """Extract 23 points from a single frame: 11 home + 11 away + 1 ball."""
    home_players = frame_json.get('homePlayersSmoothed', [])
    home_pos = np.array([[p['x'], p['y']] for p in home_players])
    
    away_players = frame_json.get('awayPlayersSmoothed', [])
    away_pos = np.array([[p['x'], p['y']] for p in away_players])
    
    ball_data = frame_json.get('ballsSmoothed')
    if ball_data is None or not isinstance(ball_data, dict):
        ball_pos = np.array([[0.0, 0.0]])
    else:
        ball_pos = np.array([[ball_data.get('x', 0.0), ball_data.get('y', 0.0)]])
    
    pos22 = np.vstack([home_pos, away_pos])
    pos23 = np.vstack([pos22, ball_pos])
    
    return pos23

def process_match(match_file, match_id):
    """
    Process a single match: average positions per second.
    
    Args:
        match_file: Path to JSONL file
        match_id: Match identifier
        
    Returns:
        seconds_data: dict with second -> list of positions
    """
    print(f"\nProcessing match {match_id} from {match_file}...")
    
    # First pass: count frames
    with open(match_file, 'r') as f:
        num_frames = sum(1 for _ in f)
    
    print(f"Found {num_frames} frames")
    
    # Second pass: group by second
    seconds_data = defaultdict(list)
    
    with open(match_file, 'r') as f:
        for line in tqdm(f, total=num_frames, desc=f"Match {match_id}"):
            try:
                frame_json = json.loads(line)
                
                # Skip frames with incomplete data
                home_players = frame_json.get('homePlayersSmoothed')
                away_players = frame_json.get('awayPlayersSmoothed')
                
                if home_players is None or len(home_players) != 11:
                    continue
                if away_players is None or len(away_players) != 11:
                    continue
                
                pos23 = extract_frame_positions(frame_json)
                
                # Ensure it's a numpy array
                pos23 = np.array(pos23, dtype=np.float32)
                
                # Skip frames with NaN
                if np.any(np.isnan(pos23)) or np.any(np.isinf(pos23)):
                    continue
                
                # Get frame number and convert to second
                frame_num = frame_json.get('frameNum', -1)
                if frame_num < 0:
                    continue
                
                second = frame_num // 30  # 30 fps -> second
                seconds_data[second].append(pos23)
                
            except (json.JSONDecodeError, AttributeError, KeyError):
                continue
    
    return seconds_data

def average_positions_per_second(seconds_data):
    """
    Average all frame positions within each second.
    
    Args:
        seconds_data: dict with second -> list of positions
        
    Returns:
        averaged_positions: (N, 23, 2) array
        seconds: (N,) array of second timestamps
    """
    averaged_positions = []
    seconds = []
    
    for second in sorted(seconds_data.keys()):
        frames = seconds_data[second]
        if len(frames) == 0:
            continue
        
        # Average all frames in this second
        avg_pos = np.mean(frames, axis=0)  # (23, 2)
        averaged_positions.append(avg_pos)
        seconds.append(second)
    
    return np.array(averaged_positions, dtype=np.float32), np.array(seconds, dtype=np.int32)

def main():
    """Extract and average positions for all matches."""
    data_path = Path('data')
    output_path = Path('outputs')
    output_path.mkdir(exist_ok=True)
    
    # Dynamically discover all match files in data folder
    print("Scanning for match files...")
    match_files = sorted(data_path.glob('match_*.jsonl'))
    
    if not match_files:
        print("Error: No match_*.jsonl files found in data/ folder")
        return
    
    # Extract match IDs from filenames
    matches = []
    for match_file in match_files:
        # Extract ID from filename like "match_3858.jsonl"
        try:
            match_id = int(match_file.stem.split('_')[1])
            matches.append({'id': match_id, 'file': match_file})
        except (IndexError, ValueError):
            print(f"Warning: Could not extract match ID from {match_file.name}, skipping...")
            continue
    
    print(f"Found {len(matches)} match files: {[m['id'] for m in matches]}")
    
    for match in matches:
        match_id = match['id']
        match_file = match['file']
        
        if not match_file.exists():
            print(f"Warning: {match_file} not found, skipping...")
            continue
        
        # Process match
        seconds_data = process_match(match_file, match_id)
        
        # Average positions per second
        print(f"Averaging positions per second...")
        positions, seconds = average_positions_per_second(seconds_data)
        
        print(f"Match {match_id}: {len(positions)} seconds of data")
        print(f"Shape: {positions.shape}")
        
        # Save to HDF5
        output_file = output_path / f'match_{match_id}_seconds.h5'
        with h5py.File(output_file, 'w') as hf:
            hf.create_dataset('positions', data=positions, compression='gzip')
            hf.create_dataset('seconds', data=seconds, compression='gzip')
            hf.attrs['match_id'] = match_id
            hf.attrs['num_seconds'] = len(positions)
            hf.attrs['shape'] = str(positions.shape)
        
        print(f"Saved to {output_file}")
        print(f"Sample second 0 shape: {positions[0].shape}")
        print(f"Ball position (second 0): {positions[0][22]}")

if __name__ == '__main__':
    main()
