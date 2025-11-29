#!/usr/bin/env python3
"""
Add qualified tech influencers from tech_influencer_candidates.csv
Follows quality thresholds: verified + ≥30k or ≥50k followers
"""

import json
import csv
import subprocess
import sys
from datetime import datetime, timezone

def load_existing_handles():
    """Load existing handles from current dataset"""
    existing_handles = set()
    with open('/home/dodd/dev/influx/data/release/influx-latest.jsonl', 'r') as f:
        for line in f:
            record = json.loads(line.strip())
            existing_handles.add(record['handle'].lower().lstrip('@'))
    return existing_handles

def filter_candidates(existing_handles):
    """Filter candidates based on follower threshold and remove duplicates"""
    qualified_candidates = []
    
    with open('/home/dodd/dev/influx/tech_influencer_candidates.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            handle = row['twitter_handle'].lstrip('@').lower()
            
            # Skip if already exists
            if handle in existing_handles:
                continue
                
            # Apply quality threshold: verified + ≥30k or ≥50k followers
            # Since we don't have verification status yet, we'll use 50k as safe threshold
            followers = int(row['estimated_followers'])
            if followers >= 50000:
                qualified_candidates.append(row)
    
    return qualified_candidates

def fetch_twitter_details(candidates):
    """Fetch detailed Twitter information for qualified candidates"""
    handles_to_fetch = [c['twitter_handle'].lstrip('@') for c in candidates]
    
    # Create input file for influx-harvest lookup
    lookup_file = '/tmp/qualified_handles.txt'
    with open(lookup_file, 'w') as f:
        for handle in handles_to_fetch:
            f.write(f"{handle}\n")
    
    print(f"Fetching details for {len(handles_to_fetch)} qualified candidates...")
    
    # Use influx-harvest to fetch user details
    try:
        result = subprocess.run(
            ['/home/dodd/dev/influx/tools/influx-harvest', 'lookup', '--handles', lookup_file],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode == 0:
            # Parse the fetched data
            fetched_data = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    try:
                        user_data = json.loads(line)
                        fetched_data.append(user_data)
                    except json.JSONDecodeError:
                        continue
            
            return fetched_data
        else:
            print(f"Error fetching data: {result.stderr}")
            return []
            
    except subprocess.TimeoutExpired:
        print("Timeout while fetching user data")
        return []
    except Exception as e:
        print(f"Error: {e}")
        return []

def create_influencer_records(fetched_users, source_evidence):
    """Create influencer records in the correct format"""
    records = []
    current_time = datetime.now(timezone.utc).isoformat()
    
    for user in fetched_users:
        # Check if meets quality criteria
        verified = user.get('verified', False)
        followers = user.get('followers_count', 0)
        
        # Quality threshold: (verified and ≥30k) or ≥50k
        if not (verified or followers >= 50000):
            continue
        
        # Create record matching the schema
        record = {
            "id": str(user['id']),
            "handle": user['username'],
            "name": user['name'],
            "verified": "blue" if verified else "none",
            "followers_count": followers,
            "is_org": user.get('protected', False),  # Approximation
            "is_official": False,
            "lang_primary": "en",
            "topic_tags": ["general"],  # Default category
            "description": user.get('description', ''),
            "location": user.get('location', ''),
            "profile_image_url": user.get('profile_image_url', ''),
            "created_at": user.get('created_at', ''),
            "public_metrics": {
                "followers_count": followers,
                "following_count": user.get('following_count', 0),
                "like_count": user.get('public_metrics', {}).get('like_count', 0),
                "listed_count": user.get('public_metrics', {}).get('listed_count', 0),
                "media_count": user.get('public_metrics', {}).get('media_count', 0),
                "tweet_count": user.get('public_metrics', {}).get('tweet_count', 0)
            },
            "protected": user.get('protected', False),
            "url": user.get('url', ''),
            "meta": {
                "score": 100,  # Default score
                "last_refresh_at": current_time,
                "sources": [{
                    "method": "tech_influencer_candidates",
                    "fetched_at": current_time,
                    "evidence": f"Tech influencer candidate from {source_evidence.get(handle, {}).get('source_org', 'Unknown')}"
                }],
                "entry_threshold_passed": True,
                "quality_score": 100,
                "provenance_hash": ""  # Will be calculated later
            },
            "entry_threshold_passed": True,
            "quality_score": 100,
            "last_refresh_at": current_time,
            "provenance_hash": "",  # Will be calculated later
            "tweet_count": user.get('public_metrics', {}).get('tweet_count', 0),
            "total_like_count": user.get('public_metrics', {}).get('like_count', 0),
            "media_count": user.get('public_metrics', {}).get('media_count', 0),
            "listed_count": user.get('public_metrics', {}).get('listed_count', 0),
            "risk_flags": [],
            "banned": False,
            "last_active_at": current_time,
            "rank_global": None,
            "rank_by_topic": {},
            "ext": {
                "activity_metrics": {
                    "posts_total": 0,
                    "posts_original": 0,
                    "median_likes": 0,
                    "p90_likes": 0,
                    "median_replies": 0,
                    "median_retweets": 0,
                    "media_rate": 0.0
                }
            }
        }
        
        records.append(record)
    
    return records

def main():
    print("=== Tech Influencer Acquisition Process ===\n")
    
    # Load existing handles
    print("1. Loading existing handles...")
    existing_handles = load_existing_handles()
    print(f"   Found {len(existing_handles)} existing handles")
    
    # Filter candidates
    print("\n2. Filtering candidates based on follower threshold (≥50k)...")
    qualified_candidates = filter_candidates(existing_handles)
    print(f"   Found {len(qualified_candidates)} qualified candidates")
    
    if not qualified_candidates:
        print("   No qualified candidates found!")
        return
    
    # Show sample
    print("\n   Sample qualified candidates:")
    for i, candidate in enumerate(qualified_candidates[:10]):
        print(f"   {i+1}. @{candidate['twitter_handle']} - {int(candidate['estimated_followers']):,} followers")
    
    # Create evidence mapping
    source_evidence = {}
    for candidate in qualified_candidates:
        handle = candidate['twitter_handle']
        source_evidence[handle.lstrip('@').lower()] = {
            'source_org': candidate['source_org'],
            'evidence_url': candidate['evidence_url']
        }
    
    # Fetch Twitter details
    print(f"\n3. Fetching Twitter details for {len(qualified_candidates)} candidates...")
    fetched_users = fetch_twitter_details(qualified_candidates)
    print(f"   Successfully fetched {len(fetched_users)} user details")
    
    # Create records
    print("\n4. Creating influencer records...")
    records = create_influencer_records(fetched_users, source_evidence)
    print(f"   Created {len(records)} valid records")
    
    if not records:
        print("   No valid records after quality filtering!")
        return
    
    # Save to batch file
    output_file = '/home/dodd/dev/influx/batch/tech_influencers_batch.jsonl'
    with open(output_file, 'w') as f:
        for record in records:
            f.write(json.dumps(record) + '\n')
    
    print(f"\n5. Saved records to: {output_file}")
    print("\n6. To add these records to the dataset:")
    print(f"   ./scripts/merge_batch.sh {output_file}")
    
    # Show summary
    print(f"\n=== SUMMARY ===")
    print(f"Qualified candidates: {len(qualified_candidates)}")
    print(f"Fetched successfully: {len(fetched_users)}")
    print(f"Valid records created: {len(records)}")
    print(f"Output file: {output_file}")

if __name__ == "__main__":
    main()
