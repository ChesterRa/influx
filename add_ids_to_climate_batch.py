#!/usr/bin/env python3
"""Add fetched user IDs to climate-tech batch"""

import json
import hashlib
from pathlib import Path

# Fetched user data from Twitter API
user_data = {
    "MichaelEMann": "384923143",
    "ClimateOfGavin": "989633635", 
    "KevinClimate": "813477602",
    "hausfath": "15305044",
    "ClimateGroup": "21866534",
    "Peters_Glen": "917421961",
    "khayhoe": "34317032",
    "ClimateHuman": "881615056437297152",
    "alexandrabuis": "1481576034"
}

# Load original batch
records = []
with open('data/release/climate_tech_batch_20251212.jsonl') as f:
    for line in f:
        if line.strip():
            records.append(json.loads(line))

# Process and add IDs
processed = []
for r in records:
    handle = r.get('handle', '')
    
    # Convert record to proper format
    converted = {
        "id": user_data.get(handle, "0"),  # Use fetched ID or 0 if not found
        "handle": handle,
        "name": r.get('display_name', r.get('name', '')),
        "description": r.get('description', ''),
        "followers_count": r['follower_count'],
        "verified": "blue" if r.get('verified') else "none",
        "is_org": r.get('is_org', False),
        "is_official": r.get('is_official', False),
        "lang_primary": r.get('lang_primary', 'en'),
        "topic_tags": ["climate_tech"],
        "entry_threshold_passed": (r.get('verified') and r['follower_count'] >= 30000) or r['follower_count'] >= 50000,
        "meta": {
            "sources": [{
                "method": r.get('source', 'twitter_profile'),
                "fetched_at": r.get('fetched_at'),
                "evidence": r.get('evidence', '')
            }],
            "provenance_hash": ""
        }
    }
    
    # Calculate provenance hash
    hash_data = {
        "id": converted["id"],
        "handle": converted["handle"],
        "name": converted["name"],
        "verified": converted["verified"],
        "followers_count": converted["followers_count"],
        "sources": converted["meta"]["sources"]
    }
    canonical = json.dumps(hash_data, sort_keys=True, separators=(',', ':'))
    converted["meta"]["provenance_hash"] = hashlib.sha256(canonical.encode()).hexdigest()
    
    # Filter out the one with only 1 follower
    if converted['followers_count'] < 1000:
        print(f"Skipping @{handle} - too few followers ({converted['followers_count']})")
        continue
    
    processed.append(converted)
    print(f"Processed @{handle}: ID={converted['id']}, Followers={converted['followers_count']:,}")

# Write processed batch
with open('data/release/climate_tech_batch_with_ids_20251213.jsonl', 'w') as f:
    for record in processed:
        f.write(json.dumps(record) + '\n')

print(f"\n✅ Processed {len(processed)} records")
print(f"Output: data/release/climate_tech_batch_with_ids_20251213.jsonl")
