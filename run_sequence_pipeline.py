"""
Run the sequence similarity detection pipeline.
Finds similar n-consecutive frame sequences between matches.
"""
import subprocess
import sys
from pathlib import Path

def run_step(script_name, description):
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
    print("Sequence Similarity Detection Pipeline")
    print("="*60)
    
    # Check if prerequisite data exists
    output_path = Path('outputs')
    sig_files = list(output_path.glob('match_*_signatures.npz'))
    
    if len(sig_files) < 2:
        print("[ERROR] Need signature files from at least 2 matches!")
        print("\nRun this first:")
        print("  python run_cross_match_pipeline.py")
        sys.exit(1)
    
    print(f"Found {len(sig_files)} match signature files")
    
    # Run sequence similarity detection
    run_step("08_sequence_similarity_fast.py", 
             "Finding similar n-consecutive frame sequences (FAST)")
    
    print("\n" + "="*60)
    print("[OK] Pipeline completed successfully!")
    print("="*60)
    print("\nOutput file:")
    print("  outputs/sequence_similarities.json")
    print("\nNext: Start the UI")
    print("  Terminal 1: cd api && python server.py")
    print("  Terminal 2: cd ui && npm start")
    print("  Then switch to 'Sequence Mode' in the UI")

if __name__ == '__main__':
    main()
