"""
Step 8: Sequence Similarity Detection
Find similar n-consecutive frame sequences between matches.
Example: frames [3,4,5] in match1 similar to frames [6,7,8] in match2

Input: outputs/match_*_signatures.npz
Output: outputs/sequence_similarities.json
"""
import numpy as np
from pathlib import Path
from sklearn.neighbors import NearestNeighbors
import json
from tqdm import tqdm
import h5py
from scipy.spatial.distance import euclidean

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

def compute_sequence_distance(seq1_sigs, seq2_sigs):
    """
    Compute distance between two sequences of signatures.
    Uses average Euclidean distance across all frames in sequence.
    
    Args:
        seq1_sigs: (n, d) array of n signatures
        seq2_sigs: (n, d) array of n signatures
        
    Returns:
        distance: Average distance across sequence
    """
    if len(seq1_sigs) != len(seq2_sigs):
        raise ValueError("Sequences must have same length")
    
    # Vectorized computation - much faster
    distances = np.linalg.norm(seq1_sigs - seq2_sigs, axis=1)
    return np.mean(distances)

def flatten_sequence(seq_sigs):
    """Flatten sequence of signatures into single vector."""
    return seq_sigs.flatten()

def compute_sequence_distances_batch(seq1_sigs, all_seq2_sigs):
    """
    Compute distances from one sequence to all sequences in batch.
    Much faster than computing one at a time.
    
    Args:
        seq1_sigs: (n, d) array - single sequence
        all_seq2_sigs: (m, n, d) array - m sequences
        
    Returns:
        distances: (m,) array of distances
    """
    # Compute frame-wise distances for all sequences at once
    # Shape: (m, n)
    frame_distances = np.linalg.norm(all_seq2_sigs - seq1_sigs[np.newaxis, :, :], axis=2)
    # Average across frames
    return np.mean(frame_distances, axis=1)

def compute_sequence_distance_dtw(seq1_sigs, seq2_sigs):
    """
    Compute distance using Dynamic Time Warping (DTW).
    Allows slight temporal variations in the sequence.
    
    Args:
        seq1_sigs: (n, d) array of n signatures
        seq2_sigs: (m, d) array of m signatures
        
    Returns:
        distance: DTW distance
    """
    n, m = len(seq1_sigs), len(seq2_sigs)
    
    # Initialize DTW matrix
    dtw = np.full((n + 1, m + 1), np.inf)
    dtw[0, 0] = 0
    
    # Fill DTW matrix
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = euclidean(seq1_sigs[i-1], seq2_sigs[j-1])
            dtw[i, j] = cost + min(dtw[i-1, j],    # insertion
                                    dtw[i, j-1],    # deletion
                                    dtw[i-1, j-1])  # match
    
    # Normalize by sequence length
    return dtw[n, m] / max(n, m)

def find_sequence_similarities(match1_id, match2_id, sequence_length=3, 
                               top_k=10, stride=1, use_dtw=False,
                               max_distance_threshold=None):
    """
    Find similar n-consecutive frame sequences between two matches.
    
    Args:
        match1_id: First match ID
        match2_id: Second match ID
        sequence_length: Number of consecutive frames to compare (e.g., 3)
        top_k: Number of similar sequences to find per query sequence
        stride: Step size for sliding window (1 = every frame, 2 = every other frame)
        use_dtw: Use Dynamic Time Warping instead of simple average
        max_distance_threshold: Only return sequences below this distance
        
    Returns:
        similarities: List of sequence similarity pairs
    """
    print(f"\nFinding {sequence_length}-frame sequence similarities...")
    print(f"Match {match1_id} vs Match {match2_id}")
    
    # Load data
    print("Loading match data...")
    match1 = load_match_data(match1_id)
    match2 = load_match_data(match2_id)
    
    print(f"Match {match1_id}: {len(match1['signatures'])} seconds")
    print(f"Match {match2_id}: {len(match2['signatures'])} seconds")
    
    # Create sliding windows for both matches
    print(f"Creating sequences (length={sequence_length}, stride={stride})...")
    
    match1_sequences = []
    match1_metadata = []
    
    for i in range(0, len(match1['signatures']) - sequence_length + 1, stride):
        seq_sigs = match1['signatures'][i:i+sequence_length]
        seq_seconds = match1['seconds'][i:i+sequence_length]
        seq_indices = match1['valid_indices'][i:i+sequence_length]
        
        match1_sequences.append(seq_sigs)
        match1_metadata.append({
            'start_idx': i,
            'seconds': seq_seconds,
            'indices': seq_indices
        })
    
    match2_sequences = []
    match2_metadata = []
    
    for i in range(0, len(match2['signatures']) - sequence_length + 1, stride):
        seq_sigs = match2['signatures'][i:i+sequence_length]
        seq_seconds = match2['seconds'][i:i+sequence_length]
        seq_indices = match2['valid_indices'][i:i+sequence_length]
        
        match2_sequences.append(seq_sigs)
        match2_metadata.append({
            'start_idx': i,
            'seconds': seq_seconds,
            'indices': seq_indices
        })
    
    print(f"Match {match1_id}: {len(match1_sequences)} sequences")
    print(f"Match {match2_id}: {len(match2_sequences)} sequences")
    
    # Compute pairwise sequence distances
    print("Computing sequence similarities...")
    similarities = []
    
    distance_func = compute_sequence_distance_dtw if use_dtw else compute_sequence_distance
    
    for i, seq1 in enumerate(tqdm(match1_sequences, desc="Comparing sequences")):
        # Compute distances to all match2 sequences
        distances = []
        for seq2 in match2_sequences:
            dist = distance_func(seq1, seq2)
            distances.append(dist)
        
        # Get top-k most similar
        distances = np.array(distances)
        top_indices = np.argsort(distances)[:top_k]
        
        # Build similarity pairs
        meta1 = match1_metadata[i]
        
        for rank, j in enumerate(top_indices):
            distance = float(distances[j])
            
            # Apply distance threshold if specified
            if max_distance_threshold and distance > max_distance_threshold:
                continue
            
            meta2 = match2_metadata[j]
            
            seq_indices1 = meta1['indices']
            seq_indices2 = meta2['indices']
            positions1 = [match1['positions'][idx].tolist() for idx in seq_indices1]
            positions2 = [match2['positions'][idx].tolist() for idx in seq_indices2]
            
            similarities.append({
                'id': f"{match1_id}_seq{i}_{match2_id}_seq{j}",
                'match1_id': match1_id,
                'match1_start_second': int(meta1['seconds'][0]),
                'match1_end_second': int(meta1['seconds'][-1]),
                'match1_start_time': second_to_time(meta1['seconds'][0]),
                'match1_end_time': second_to_time(meta1['seconds'][-1]),
                'match1_seconds': [int(s) for s in meta1['seconds']],
                'match2_id': match2_id,
                'match2_start_second': int(meta2['seconds'][0]),
                'match2_end_second': int(meta2['seconds'][-1]),
                'match2_start_time': second_to_time(meta2['seconds'][0]),
                'match2_end_time': second_to_time(meta2['seconds'][-1]),
                'match2_seconds': [int(s) for s in meta2['seconds']],
                'sequence_length': sequence_length,
                'distance': round(distance, 4),
                'rank': rank + 1,
                'positions1': positions1,  # List of positions for each frame
                'positions2': positions2
            })
    
    return similarities

def main():
    """Generate sequence similarities."""
    output_path = Path('outputs')
    
    # Find all matches
    sig_files = sorted(output_path.glob('match_*_signatures.npz'))
    match_ids = [int(f.stem.split('_')[1]) for f in sig_files]
    
    print(f"Found {len(match_ids)} matches: {match_ids}")
    
    if len(match_ids) < 2:
        print("Error: Need at least 2 matches for cross-match comparison")
        return
    
    # Configuration
    match1_id = match_ids[0]
    match2_id = match_ids[1]
    sequence_length = 3  # Number of consecutive frames
    top_k = 5  # Top-k similar sequences per query
    stride = 1  # Sliding window stride
    use_dtw = False  # Use DTW or simple average
    max_distance_threshold = 5.0  # Only keep sequences below this distance
    
    print(f"\nConfiguration:")
    print(f"  Sequence length: {sequence_length} frames")
    print(f"  Top-k per sequence: {top_k}")
    print(f"  Stride: {stride}")
    print(f"  Distance method: {'DTW' if use_dtw else 'Average Euclidean'}")
    print(f"  Max distance threshold: {max_distance_threshold}")
    
    # Find similarities
    similarities = find_sequence_similarities(
        match1_id, match2_id,
        sequence_length=sequence_length,
        top_k=top_k,
        stride=stride,
        use_dtw=use_dtw,
        max_distance_threshold=max_distance_threshold
    )
    
    print(f"\nGenerated {len(similarities)} sequence similarity pairs")
    
    # Save to JSON
    json_file = output_path / 'sequence_similarities.json'
    with open(json_file, 'w') as f:
        json.dump(similarities, f, indent=2)
    
    print(f"Saved to {json_file}")
    print(f"File size: {json_file.stat().st_size / 1024 / 1024:.1f} MB")
    
    # Print statistics
    if similarities:
        distances = [s['distance'] for s in similarities]
        print(f"\nDistance statistics:")
        print(f"  Min: {min(distances):.4f}")
        print(f"  Max: {max(distances):.4f}")
        print(f"  Mean: {np.mean(distances):.4f}")
        print(f"  Median: {np.median(distances):.4f}")
        
        # Print top 10 most similar sequences
        print(f"\nTop 10 most similar sequences:")
        sorted_sims = sorted(similarities, key=lambda x: x['distance'])
        for i, sim in enumerate(sorted_sims[:10], 1):
            print(f"{i}. Match {sim['match1_id']} [{sim['match1_start_time']}-{sim['match1_end_time']}] <-> "
                  f"Match {sim['match2_id']} [{sim['match2_start_time']}-{sim['match2_end_time']}]: "
                  f"distance = {sim['distance']:.4f}")

if __name__ == '__main__':
    main()
