#!/usr/bin/env python3
"""
Update tech influencers batch file with real Twitter IDs
"""

import json
from datetime import datetime, timezone

def update_records():
    """Update records with real Twitter IDs from MCP"""
    
    # Real IDs from MCP
    real_ids = {
        "stripe": "102812444",
        "microsoft": "74286565", 
        "google": "20536157",
        "cloudflare": "32499999",
        "vercel": "4686835494"
    }
    
    # Read existing records
    with open('/home/dodd/dev/influx/batch/high_profile_tech_influencers.jsonl', 'r') as f:
        records = []
        for line in f:
            record = json.loads(line.strip())
            # Update ID
            handle = record['handle']
            if handle in real_ids:
                record['id'] = real_ids[handle]
                print(f"Updated @{handle} ID to {real_ids[handle]}")
            records.append(record)
    
    # Write back
    with open('/home/dodd/dev/influx/batch/high_profile_tech_influencers_fixed.jsonl', 'w') as f:
        for record in records:
            f.write(json.dumps(record) + '\n')
    
    print(f"\nUpdated file: high_profile_tech_influencers_fixed.jsonl")
    return records

def main():
    print("=== Updating Tech Influencer IDs ===\n")
    records = update_records()
    
    print("\nUpdated records:")
    for record in records:
        print(f"  @{record['handle']}: {record['id']}")

if __name__ == "__main__":
    main()
