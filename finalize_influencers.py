#!/usr/bin/env python3
"""
Finalize tech influencers batch with required provenance_hash
"""

import json
import hashlib
from datetime import datetime, timezone

def add_provenance_hashes():
    """Add provenance_hash to each record"""
    
    with open('/home/dodd/dev/influx/batch/high_profile_tech_influencers_fixed.jsonl', 'r') as f:
        records = []
        for line in f:
            record = json.loads(line.strip())
            
            # Create hash from id and handle
            hash_input = f"{record['id']}_{record['handle']}_{datetime.now(timezone.utc).isoformat()}"
            hash_val = hashlib.sha256(hash_input.encode()).hexdigest()
            
            # Update provenance_hash in both locations
            record['provenance_hash'] = hash_val
            record['meta']['provenance_hash'] = hash_val
            
            records.append(record)
    
    # Write back
    output_file = '/home/dodd/dev/influx/batch/tech_influencers_final.jsonl'
    with open(output_file, 'w') as f:
        for record in records:
            f.write(json.dumps(record) + '\n')
    
    print(f"Added provenance_hash to {len(records)} records")
    print(f"Saved to: {output_file}")
    
    return records, output_file

def main():
    print("=== Finalizing Tech Influencers ===\n")
    records, output_file = add_provenance_hashes()
    
    print("\nFinal records:")
    for i, record in enumerate(records[:5]):
        print(f"  {i+1}. @{record['handle']} - ID: {record['id']} - {record['followers_count']:,} followers")
    
    print(f"\nTo merge into dataset:")
    print(f"  ./scripts/merge_batch.sh {output_file}")

if __name__ == "__main__":
    main()
