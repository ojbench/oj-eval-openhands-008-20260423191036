#!/usr/bin/env python3
"""
Wrapper script to submit multiple problems at once
"""

import sys
import os
import json
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from acmoj_client import ACMOJClient

def main():
    if len(sys.argv) < 2 or sys.argv[1] != 'submit':
        print("Usage: python3 submit_wrapper.py submit --problem-id 2276,2277,...")
        sys.exit(1)
    
    # Parse arguments
    problem_ids_str = None
    for i, arg in enumerate(sys.argv):
        if arg == '--problem-id' and i + 1 < len(sys.argv):
            problem_ids_str = sys.argv[i + 1]
            break
    
    if not problem_ids_str:
        print("Error: --problem-id not provided")
        sys.exit(1)
    
    # Parse comma-separated problem IDs
    problem_ids = [int(pid.strip()) for pid in problem_ids_str.split(',')]
    
    # Get token
    token = os.environ.get('ACMOJ_TOKEN')
    if not token:
        print("Error: ACMOJ_TOKEN not set")
        sys.exit(1)
    
    # Create client
    client = ACMOJClient(token)
    
    # Submit each problem
    submission_ids = []
    for pid in problem_ids:
        # Find corresponding .mv file
        code_file = f"code/{pid}.mv"
        if not os.path.exists(code_file):
            print(f"Warning: {code_file} not found, skipping problem {pid}")
            continue
        
        # Read code
        with open(code_file, 'r') as f:
            code = f.read()
        
        # Try different language codes
        for lang in ['cpp']:
            print(f"Submitting problem {pid} with language '{lang}'...")
            result = client.submit_code(pid, lang, code)
            if result and 'id' in result:
                print(f"✓ Problem {pid} submitted successfully (submission_id: {result['id']})")
                submission_ids.append((pid, result['id']))
                break
            else:
                print(f"✗ Failed to submit problem {pid} with language '{lang}'")
        else:
            print(f"✗✗ Failed to submit problem {pid} with all language codes")
        
        # Wait a bit between submissions
        time.sleep(1)
    
    # Print summary
    print("\n=== Submission Summary ===")
    for pid, sid in submission_ids:
        print(f"Problem {pid}: submission_id={sid}")
    
    # Save submission IDs
    with open('submission_ids.json', 'w') as f:
        json.dump(submission_ids, f, indent=2)
    print(f"\nSubmission IDs saved to submission_ids.json")

if __name__ == '__main__':
    main()
