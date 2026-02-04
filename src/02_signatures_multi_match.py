"""
Step 2 & 3: Compute signatures for multiple matches.
Input: outputs/match_*_seconds.h5
Output: outputs/match_*_signatures.npz
"""
import numpy as np
import h5py
from pathlib import Path
from sklearn.cluster import KMeans
from scipy.spatial import ConvexHull
from tqdm import tqdm

def normalize_positions(pos23):
    """Normalize positions by subtracting centroid."""
    centroid = np.mean(pos23, axis=0)
    pos23_centered = pos23 - centroid
    return pos23_centered, centroid

def compute_signature_fast(pos23_centered, kmeans_model):
    """Compute signature using pre-trained k-means."""
    labels = kmeans_model.predict(pos23_centered)
    centroids = kmeans_model.cluster_centers_
    
    ball_cluster = labels[22]
    rel_ball = pos23_centered[22]
    
    player_positions = pos23_centered[:22]
    distances = np.linalg.norm(player_positions - rel_ball, axis=1)
    min_player_dist = np.min(distances)
    
    try:
        hull = ConvexHull(pos23_centered)
        area = hull.volume
        length = np.ptp(pos23_centered[:, 1])
        width = np.ptp(pos23_centered[:, 0])
    except:
        area = 0.0
        length = np.ptp(pos23_centered[:, 1])
        width = np.ptp(pos23_centered[:, 0])
    
    signature = {
        'centroids': centroids,
        'ball_cluster': ball_cluster,
        'rel_ball': rel_ball,
        'min_player_dist': min_player_dist,
        'hull_area': area,
        'hull_length': length,
        'hull_width': width
    }
    
    return signature

def signatures_to_vector(sig):
    """Convert signature dict to flat vector."""
    return np.hstack([
        sig['centroids'].flatten(),
        [sig['ball_cluster']],
        sig['rel_ball'],
        [sig['min_player_dist']],
        [sig['hull_area']],
        [sig['hull_length']],
        [sig['hull_width']]
    ])

def process_match(match_id):
    """Process signatures for a single match."""
    output_path = Path('outputs')
    input_file = output_path / f'match_{match_id}_seconds.h5'
    output_file = output_path / f'match_{match_id}_signatures.npz'
    
    print(f"\n{'='*60}")
    print(f"Processing Match {match_id}")
    print(f"{'='*60}")
    
    print(f"Loading positions from {input_file}...")
    with h5py.File(input_file, 'r') as hf:
        positions = hf['positions'][:]
        seconds = hf['seconds'][:]
    
    num_seconds = len(positions)
    print(f"Processing {num_seconds} seconds...")
    
    # Filter and normalize
    print("Filtering and normalizing...")
    valid_positions = []
    valid_indices = []
    
    for i in tqdm(range(num_seconds), desc="Filtering"):
        pos23 = positions[i]
        
        if np.any(np.isnan(pos23)) or np.any(np.isinf(pos23)):
            continue
        
        pos23_centered, _ = normalize_positions(pos23)
        valid_positions.append(pos23_centered)
        valid_indices.append(i)
    
    valid_positions = np.array(valid_positions)
    valid_indices = np.array(valid_indices)
    print(f"Valid seconds: {len(valid_positions)} / {num_seconds}")
    
    return valid_positions, valid_indices, seconds

def main():
    """Compute signatures for all matches using shared k-means."""
    output_path = Path('outputs')
    
    # Find all match files
    match_files = sorted(output_path.glob('match_*_seconds.h5'))
    match_ids = [int(f.stem.split('_')[1]) for f in match_files]
    
    print(f"Found {len(match_ids)} matches: {match_ids}")
    
    # Step 1: Load all matches
    all_valid_positions = []
    match_data = {}
    
    for match_id in match_ids:
        valid_positions, valid_indices, seconds = process_match(match_id)
        all_valid_positions.append(valid_positions)
        match_data[match_id] = {
            'positions': valid_positions,
            'indices': valid_indices,
            'seconds': seconds
        }
    
    # Step 2: Train global k-means on combined sample
    print(f"\n{'='*60}")
    print("Training Global K-Means Model")
    print(f"{'='*60}")
    
    combined_positions = np.vstack(all_valid_positions)
    print(f"Combined data: {len(combined_positions)} seconds from {len(match_ids)} matches")
    
    sample_size = min(10000, len(combined_positions))
    sample_idx = np.random.choice(len(combined_positions), sample_size, replace=False)
    sample_data = combined_positions[sample_idx].reshape(sample_size * 23, 2)
    
    kmeans = KMeans(n_clusters=12, n_init=10, random_state=42, max_iter=100)
    kmeans.fit(sample_data)
    print(f"K-means trained on {sample_size} seconds ({sample_size * 23} points)")
    
    # Step 3: Compute signatures for each match
    print(f"\n{'='*60}")
    print("Computing Signatures")
    print(f"{'='*60}")
    
    for match_id in match_ids:
        print(f"\nMatch {match_id}...")
        data = match_data[match_id]
        valid_positions = data['positions']
        valid_indices = data['indices']
        seconds = data['seconds']
        
        signatures = []
        signature_vectors = []
        
        for i in tqdm(range(len(valid_positions)), desc="Signatures"):
            pos23_centered = valid_positions[i]
            
            try:
                sig = compute_signature_fast(pos23_centered, kmeans)
                signatures.append(sig)
                sig_vec = signatures_to_vector(sig)
                signature_vectors.append(sig_vec)
            except (ValueError, np.linalg.LinAlgError):
                continue
        
        signature_vectors = np.array(signature_vectors)
        valid_seconds = seconds[valid_indices[:len(signature_vectors)]]
        
        print(f"Valid seconds: {len(signature_vectors)}")
        print(f"Signature shape: {signature_vectors.shape}")
        
        # Save
        output_file = output_path / f'match_{match_id}_signatures.npz'
        np.savez_compressed(
            output_file,
            vectors=signature_vectors,
            seconds=valid_seconds,
            valid_indices=valid_indices[:len(signature_vectors)],
            match_id=match_id
        )
        
        print(f"Saved to {output_file}")

if __name__ == '__main__':
    main()
