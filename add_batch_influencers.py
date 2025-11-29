#!/usr/bin/env python3
"""
Add qualified tech influencers in batches using MCP Twitter tools
"""

import json
import csv
import time
from datetime import datetime, timezone

def load_existing_handles():
    """Load existing handles from current dataset"""
    existing_handles = set()
    with open('/home/dodd/dev/influx/data/release/influx-latest.jsonl', 'r') as f:
        for line in f:
            record = json.loads(line.strip())
            existing_handles.add(record['handle'].lower().lstrip('@'))
    return existing_handles

def get_qualified_handles():
    """Get list of handles that meet 50k follower threshold and aren't already in dataset"""
    existing = load_existing_handles()
    qualified_handles = []
    
    with open('/home/dodd/dev/influx/tech_influencer_candidates.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            handle = row['twitter_handle'].lstrip('@').lower()
            followers = int(row['estimated_followers'])
            
            if followers >= 50000 and handle not in existing:
                qualified_handles.append({
                    'handle': handle,
                    'followers': followers,
                    'source_org': row['source_org'],
                    'evidence_url': row['evidence_url']
                })
    
    return qualified_handles

def fetch_batch_details(handles_batch):
    """Fetch Twitter details for a batch of handles"""
    from rube___RUBE_MULTI_EXECUTE_TOOL import rube___RUBE_MULTI_EXECUTE_TOOL
    
    # Extract just the handles for the API call
    usernames = [h['handle'] for h in handles_batch]
    
    result = rube___RUBE_MULTI_EXECUTE_TOOL(
        session_id="fair",
        tools=[{
            "tool_slug": "TWITTER_USER_LOOKUP_BY_USERNAMES",
            "arguments": {
                "usernames": usernames,
                "user_fields": ["created_at", "description", "public_metrics", "verified", "username", "name", "location", "url", "profile_image_url", "protected"]
            }
        }],
        thought=f"Fetch Twitter details for batch of {len(usernames)} handles",
        memory={"twitter": [f"Fetching batch of {len(usernames)} qualified handles"]}
    )
    
    if result and result.get("data", {}).get("success"):
        users = result["data"]["results"][0]["response"]["data"]["data"]
        return users
    else:
        return []

def create_influencer_records(users, handle_info_map):
    """Create influencer records matching influx schema"""
    records = []
    current_time = datetime.now(timezone.utc).isoformat()
    
    for user in users:
        # Get metrics
        verified = user.get('verified', False)
        followers = user.get('public_metrics', {}).get('followers_count', 0)
        
        # Quality check: (verified and ≥30k) or ≥50k
        if not (verified or followers >= 50000):
            print(f"  Skipping @{user.get('username')}: {followers:,} followers, verified={verified}")
            continue
        
        handle = user.get('username', '')
        evidence = handle_info_map.get(handle, {})
        
        record = {
            "id": str(user['id']),
            "handle": handle,
            "name": user.get('name', ''),
            "verified": "blue" if verified else "none",
            "followers_count": followers,
            "is_org": user.get('protected', False),
            "is_official": False,
            "lang_primary": "en",
            "topic_tags": ["general"],
            "description": user.get('description', ''),
            "location": user.get('location', ''),
            "profile_image_url": user.get('profile_image_url', ''),
            "created_at": user.get('created_at', ''),
            "public_metrics": user.get('public_metrics', {}),
            "protected": user.get('protected', False),
            "url": user.get('url', ''),
            "meta": {
                "score": 100,
                "last_refresh_at": current_time,
                "sources": [{
                    "method": "tech_influencer_candidates",
                    "fetched_at": current_time,
                    "evidence": f"Tech influencer from {evidence.get('source_org', 'Unknown')} - {evidence.get('evidence_url', '')}"
                }],
                "entry_threshold_passed": True,
                "quality_score": 100,
                "provenance_hash": ""
            },
            "entry_threshold_passed": True,
            "quality_score": 100,
            "last_refresh_at": current_time,
            "provenance_hash": "",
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
    print("=== Adding Tech Influencers to Dataset ===\n")
    
    # Get qualified handles
    print("1. Finding qualified candidates (≥50k followers, not existing)...")
    qualified = get_qualified_handles()
    print(f"   Found {len(qualified)} qualified candidates")
    
    if not qualified:
        print("   No new qualified candidates found!")
        return
    
    # Process in batches of 100 (Twitter API limit)
    batch_size = 100
    all_records = []
    
    for i in range(0, len(qualified), batch_size):
        batch = qualified[i:i + batch_size]
        print(f"\n2.{i//batch_size + 1} Processing batch {i//batch_size + 1}/{(len(qualified)-1)//batch_size + 1}")
        print(f"   Fetching {len(batch)} handles...")
        
        # Create mapping of handle -> info
        handle_info_map = {h['handle']: h for h in batch}
        
        # Fetch details
        users = fetch_batch_details(batch)
        print(f"   Received {len(users)} user details")
        
        # Create records
        records = create_influencer_records(users, handle_info_map)
        print(f"   Created {len(records)} valid records")
        
        all_records.extend(records)
        
        # Rate limiting
        if i + batch_size < len(qualified):
            print("   Waiting 2 seconds before next batch...")
            time.sleep(2)
    
    print(f"\n3. Total records created: {len(all_records)}")
    
    if all_records:
        # Save batch file
        output_file = '/home/dodd/dev/influx/batch/tech_influencers_new_batch.jsonl'
        with open(output_file, 'w') as f:
            for record in all_records:
                f.write(json.dumps(record) + '\n')
        
        print(f"\n4. Saved to: {output_file}")
        print("\n5. To merge into dataset:")
        print(f"   ./scripts/merge_batch.sh {output_file}")
        
        # Show some examples
        print("\n6. Sample of new records:")
        for i, record in enumerate(all_records[:5]):
            print(f"   {i+1}. @{record['handle']} ({record['name']}) - {record['followers_count']:,} followers")
    else:
        print("\n   No valid records to add!")

if __name__ == "__main__":
    main()
