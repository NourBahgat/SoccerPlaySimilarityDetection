"""
Run the cross-match similarity pipeline.
"""
import subprocess
import sys
from pathlib import Path

def run_step(script_name, description):
    """Run a pipeline step."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}\n")
    
    result = subprocess.run([sys.executable, f"src/{script_name}"], 
                          capture_output=False)
    
    if result.returncode != 0:
        print(f"\n[ERROR] Error in {script_name}")
        sys.exit(1)
    
    print(f"\n[OK] {description} completed successfully")

def main():
    print("Cross-Match Similarity Detection Pipeline")
    print("="*60)
    
    # Check if any match data exists (dynamic discovery)
    data_dir = Path('data')
    match_files = sorted(data_dir.glob('match_*.jsonl'))
    
    # Also check root directory
    root_match_files = sorted(Path('.').glob('[0-9][0-9][0-9][0-9].jsonl'))
    
    all_files = match_files + root_match_files
    
    if len(all_files) < 2:
        print("[ERROR] Need at least 2 match data files!")
        print("Expected: data/match_*.jsonl files")
        print(f"Found {len(all_files)} files:")
        for f in all_files:
            print(f"  {f}")
        sys.exit(1)
    
    print(f"Found {len(all_files)} match files:")
    for f in all_files:
        print(f"  {f.name}")
    
    # Run pipeline steps
    run_step("01_extract_multi_match.py", 
             "Step 1: Extracting and averaging positions per second")
    run_step("02_signatures_multi_match.py", 
             "Step 2: Computing signatures for all matches")
    run_step("03_cross_match_similarity.py", 
             "Step 3: Finding cross-match similarities")
    
    print("\n" + "="*60)
    print("[OK] Pipeline completed successfully!")
    print("="*60)
    print("\nOutput files:")
    print("  outputs/match_*_seconds.h5 - Averaged positions per second")
    print("  outputs/match_*_signatures.npz - Signature vectors")
    print("  outputs/cross_match_similarities.json - Cross-match similarities")
    print("\nNext: Start the UI to visualize similarities")
    print("  Terminal 1: cd api && python server.py")
    print("  Terminal 2: cd ui && npm start")
    print("\nOptional: Run sequence detection")
    print("  python run_sequence_pipeline.py")

if __name__ == '__main__':
    main()
