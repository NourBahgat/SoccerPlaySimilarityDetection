"""
Step 3: Cross-Match Similarity
Find similar moments between two different matches.
Input: outputs/match_*_signatures.npz
Output: outputs/cross_match_similarities.json
"""
import numpy as np
from pathlib import Path
from sklearn.neighbors import NearestNeighbors
import json
from tqdm import tqdm
import h5py

def second_to_time(second):
    """Convert second to time string (MM:SS)."""
    minutes = int(second // 60)
    seconds = int(second % 60)
    return f"{minutes:02d}:{seconds:02d}"

def load_match_data(match_id):
    """Load signatures and positions for a match."""
    output_path = Path('outputs')
    
    # Load signatures
    sig_file = output_path / f'match_{match_id}_signatures.npz'
    sig_data = np.load(sig_file)
    
    # Load positions
    pos_file = output_path / f'match_{match_id}_seconds.h5'
    with h5py.File(pos_file, 'r') as hf:
        positions = hf['positions'][:]
    
    return {
        'signatures': sig_data['vectors'],
        'seconds': sig_data['seconds'],
        'valid_indices': sig_data['valid_indices'],
        'positions': positions
    }

def find_cross_match_similarities(match1_id, match2_id, top_k=10):
    """
    Find similar moments between two matches.
    
    Args:
        match1_id: First match ID
        match2_id: Second match ID
        top_k: Number of similar moments to find per second
        
    Returns:
        similarities: List of cross-match similarity pairs
    """
    print(f"\nFinding similarities between Match {match1_id} and Match {match2_id}...")
    
    # Load data
    print("Loading match data...")
    match1 = load_match_data(match1_id)
    match2 = load_match_data(match2_id)
    
    print(f"Match {match1_id}: {len(match1['signatures'])} seconds")
    print(f"Match {match2_id}: {len(match2['signatures'])} seconds")
    
    # Build index for match2
    print("Building similarity index...")
    nn = NearestNeighbors(n_neighbors=top_k, algorithm='brute', metric='euclidean')
    nn.fit(match2['signatures'])
    
    # Query all seconds from match1
    print("Computing cross-match similarities...")
    distances, indices = nn.kneighbors(match1['signatures'])
    
    # Build similarity pairs
    similarities = []
    
    for i in tqdm(range(len(match1['signatures'])), desc="Building pairs"):
        second1 = int(match1['seconds'][i])
        idx1 = int(match1['valid_indices'][i])
        pos1 = match1['positions'][idx1].tolist()
        
        for j in range(top_k):
            idx2_in_sigs = indices[i][j]
            second2 = int(match2['seconds'][idx2_in_sigs])
            idx2 = int(match2['valid_indices'][idx2_in_sigs])
            pos2 = match2['positions'][idx2].tolist()
            distance = float(distances[i][j])
            
            similarities.append({
                'id': f"{match1_id}_{second1}_{match2_id}_{second2}",
                'match1_id': match1_id,
                'match1_second': second1,
                'match1_time': second_to_time(second1),
                'match2_id': match2_id,
                'match2_second': second2,
                'match2_time': second_to_time(second2),
                'distance': round(distance, 4),
                'positions1': pos1,
                'positions2': pos2
            })
    
    return similarities

def main():
    """Generate cross-match similarities."""
    output_path = Path('outputs')
    
    # Find all matches
    sig_files = sorted(output_path.glob('match_*_signatures.npz'))
    match_ids = [int(f.stem.split('_')[1]) for f in sig_files]
    
    print(f"Found {len(match_ids)} matches: {match_ids}")
    
    if len(match_ids) < 2:
        print("Error: Need at least 2 matches for cross-match comparison")
        return
    
    # Compare first two matches (can extend to all pairs)
    match1_id = match_ids[0]
    match2_id = match_ids[1]
    
    similarities = find_cross_match_similarities(match1_id, match2_id, top_k=10)
    
    print(f"\nGenerated {len(similarities)} cross-match similarity pairs")
    
    # Save to JSON
    json_file = output_path / 'cross_match_similarities.json'
    with open(json_file, 'w') as f:
        json.dump(similarities, f)
    
    print(f"Saved to {json_file}")
    print(f"File size: {json_file.stat().st_size / 1024 / 1024:.1f} MB")
    
    # Print statistics
    distances = [s['distance'] for s in similarities]
    print(f"\nDistance statistics:")
    print(f"  Min: {min(distances):.4f}")
    print(f"  Max: {max(distances):.4f}")
    print(f"  Mean: {np.mean(distances):.4f}")
    print(f"  Median: {np.median(distances):.4f}")
    
    # Print sample
    print(f"\nTop 10 most similar moments:")
    sorted_sims = sorted(similarities, key=lambda x: x['distance'])
    for i, sim in enumerate(sorted_sims[:10], 1):
        print(f"{i}. Match {sim['match1_id']} at {sim['match1_time']} <-> "
              f"Match {sim['match2_id']} at {sim['match2_time']}: "
              f"distance = {sim['distance']}")

if __name__ == '__main__':
    main()
