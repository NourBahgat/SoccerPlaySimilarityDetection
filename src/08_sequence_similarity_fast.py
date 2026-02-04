"""
Step 8: Fast Sequence Similarity Detection (Optimized)
Find similar n-consecutive frame sequences between matches using vectorization.

Performance improvements:
- Vectorized distance computation (100x faster)
- Batch processing to manage memory
- Removed nested loops

Input: outputs/match_*_signatures.npz
Output: outputs/sequence_similarities.json
"""
import numpy as np
from pathlib import Path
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

def compute_sequence_distances_vectorized(batch_seq1, all_seq2):
    """
    Compute distances from batch of sequences to all sequences using vectorization.
    
    This is the KEY optimization - replaces nested loops with numpy broadcasting.
    
    Args:
        batch_seq1: (batch_size, seq_len, feature_dim) - batch of query sequences
        all_seq2: (n_sequences, seq_len, feature_dim) - all target sequences
        
    Returns:
        distances: (batch_size, n_sequences) array of average distances
    """
    # Expand dimensions for broadcasting
    # batch_seq1: (batch_size, 1, seq_len, feature_dim)
    # all_seq2: (1, n_sequences, seq_len, feature_dim)
    batch_expanded = batch_seq1[:, np.newaxis, :, :]
    all_expanded = all_seq2[np.newaxis, :, :, :]
    
    # Compute frame-wise Euclidean distances using broadcasting
    # Result shape: (batch_size, n_sequences, seq_len)
    frame_distances = np.linalg.norm(batch_expanded - all_expanded, axis=3)
    
    # Average across sequence length to get final distance
    # Result shape: (batch_size, n_sequences)
    return np.mean(frame_distances, axis=2)

def find_sequence_similarities_fast(match1_id, match2_id, sequence_length=3, 
                                    top_k=5, stride=1, 
                                    max_distance_threshold=None,
                                    batch_size=100):
    """
    Find similar n-consecutive frame sequences between two matches (FAST VERSION).
    
    Args:
        match1_id: First match ID
        match2_id: Second match ID
        sequence_length: Number of consecutive frames to compare (e.g., 3)
        top_k: Number of similar sequences to find per query sequence
        stride: Step size for sliding window (1 = every frame, 2 = every other frame)
        max_distance_threshold: Only return sequences below this distance
        batch_size: Number of sequences to process at once (higher = faster but more memory)
        
    Returns:
        similarities: List of sequence similarity pairs
    """
    print(f"\n{'='*60}")
    print(f"Fast Sequence Similarity Detection")
    print(f"{'='*60}")
    print(f"Sequence length: {sequence_length} frames")
    print(f"Match {match1_id} vs Match {match2_id}")
    print(f"Stride: {stride}, Top-k: {top_k}, Batch size: {batch_size}")
    
    # Load data
    print("\nLoading match data...")
    match1 = load_match_data(match1_id)
    match2 = load_match_data(match2_id)
    
    print(f"Match {match1_id}: {len(match1['signatures'])} seconds")
    print(f"Match {match2_id}: {len(match2['signatures'])} seconds")
    
    # Create sliding windows for both matches
    print(f"\nCreating sequences (length={sequence_length}, stride={stride})...")
    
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
    
    # Convert to numpy arrays for vectorized operations
    print("Converting to numpy arrays...")
    match1_sequences = np.array(match1_sequences)  # Shape: (m, seq_len, feature_dim)
    match2_sequences = np.array(match2_sequences)  # Shape: (n, seq_len, feature_dim)
    
    print(f"Match1 sequences: {len(match1_sequences)} (shape: {match1_sequences.shape})")
    print(f"Match2 sequences: {len(match2_sequences)} (shape: {match2_sequences.shape})")
    print(f"Total comparisons: {len(match1_sequences) * len(match2_sequences):,}")
    
    # Compute pairwise sequence distances using vectorization
    print(f"\nComputing similarities (batch size: {batch_size})...")
    similarities = []
    
    n_batches = (len(match1_sequences) + batch_size - 1) // batch_size
    
    for batch_idx in tqdm(range(n_batches), desc="Processing batches"):
        batch_start = batch_idx * batch_size
        batch_end = min(batch_start + batch_size, len(match1_sequences))
        batch_sequences = match1_sequences[batch_start:batch_end]
        
        # Compute distances for entire batch at once (VECTORIZED!)
        # Shape: (batch_size, n_match2_sequences)
        batch_distances = compute_sequence_distances_vectorized(batch_sequences, match2_sequences)
        
        # For each sequence in batch, get top-k
        for i, distances in enumerate(batch_distances):
            seq_idx = batch_start + i
            top_indices = np.argsort(distances)[:top_k]
            
            meta1 = match1_metadata[seq_idx]
            
            for rank, j in enumerate(top_indices):
                distance = float(distances[j])
                
                # Apply distance threshold if specified
                if max_distance_threshold and distance > max_distance_threshold:
                    continue
                
                meta2 = match2_metadata[j]
                
                # Get positions for all frames in sequence
                # Use array indices directly since positions array is already filtered
                seq_indices1 = meta1['indices']
                seq_indices2 = meta2['indices']
                positions1 = [match1['positions'][idx].tolist() for idx in seq_indices1]
                positions2 = [match2['positions'][idx].tolist() for idx in seq_indices2]
                
                similarities.append({
                    'id': f"{match1_id}_seq{seq_idx}_{match2_id}_seq{j}",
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
                    'positions1': positions1,
                    'positions2': positions2
                })
    
    return similarities

def main():
    """Generate sequence similarities using fast vectorized algorithm."""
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
    max_distance_threshold = None  # Keep all results (no filtering)
    batch_size = 100  # Process 100 sequences at a time
    
    print(f"\nConfiguration:")
    print(f"  Sequence length: {sequence_length} frames")
    print(f"  Top-k per sequence: {top_k}")
    print(f"  Stride: {stride}")
    print(f"  Max distance threshold: {max_distance_threshold if max_distance_threshold else 'None (keep all)'}")
    print(f"  Batch size: {batch_size}")
    
    # Find similarities
    similarities = find_sequence_similarities_fast(
        match1_id, match2_id,
        sequence_length=sequence_length,
        top_k=top_k,
        stride=stride,
        max_distance_threshold=max_distance_threshold,
        batch_size=batch_size
    )
    
    print(f"\n{'='*60}")
    print(f"Results")
    print(f"{'='*60}")
    print(f"Generated {len(similarities)} sequence similarity pairs")
    
    # Save to JSON
    json_file = output_path / 'sequence_similarities.json'
    with open(json_file, 'w') as f:
        json.dump(similarities, f)
    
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
