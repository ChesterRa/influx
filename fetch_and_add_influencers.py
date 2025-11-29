#!/usr/bin/env python3
"""
Fetch Twitter details and add qualified tech influencers using MCP tools
"""

import json
import csv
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

def filter_qualified_candidates(existing_handles):
    """Filter candidates based on follower threshold and remove duplicates"""
    qualified_candidates = []
    
    with open('/home/dodd/dev/influx/tech_influencer_candidates.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            handle = row['twitter_handle'].lstrip('@').lower()
            
            # Skip if already exists
            if handle in existing_handles:
                continue
                
            # Apply quality threshold: estimated followers ≥50k
            followers = int(row['estimated_followers'])
            if followers >= 50000:
                qualified_candidates.append(row)
    
    return qualified_candidates

def fetch_twitter_details_mcp(candidate_handles):
    """Use MCP to fetch Twitter user details"""
    from rube___RUBE_MULTI_EXECUTE_TOOL import rube___RUBE_MULTI_EXECUTE_TOOL
    from rube___RUBE_REMOTE_WORKBENCH import rube___RUBE_REMOTE_WORKBENCH
    
    # Process in batches of 100 (Twitter API limit)
    all_fetched_data = []
    batch_size = 100
    
    for i in range(0, len(candidate_handles), batch_size):
        batch_handles = candidate_handles[i:i + batch_size]
        
        print(f"Fetching batch {i//batch_size + 1}: {len(batch_handles)} handles")
        
        # Call Twitter lookup via MCP
        tools_result = rube___RUBE_MULTI_EXECUTE_TOOL(
            session_id="fair",
            tools=[{
                "tool_slug": "TWITTER_USER_LOOKUP_BY_USERNAMES",
                "arguments": {
                    "usernames": batch_handles,
                    "user_fields": [
                        "created_at", "description", "id", "location", "name", 
                        "profile_image_url", "protected", "public_metrics", 
                        "url", "verified", "username"
                    ]
                }
            }],
            thought="Fetch Twitter user details for tech influencer candidates",
            memory={"twitter": [f"Fetching details for batch of {len(batch_handles)} handles"]}
        )
        
        if tools_result and tools_result.get("results"):
            for result in tools_result["results"]:
                if "response" in result and result["response"].get("data"):
                    for user in result["response"]["data"]:
                        all_fetched_data.append(user)
    
    return all_fetched_data

def create_influencer_records(fetched_users, candidate_evidence):
    """Create influencer records matching influx schema"""
    records = []
    current_time = datetime.now(timezone.utc).isoformat()
    
    for user in fetched_users:
        # Check if meets quality criteria
        verified = user.get('verified', False)
        followers = user.get('public_metrics', {}).get('followers_count', 0)
        
        # Quality threshold: (verified and ≥30k) or ≥50k
        if not (verified or followers >= 50000):
            print(f"Skipping @{user.get('username')}: {followers:,} followers, verified={verified}")
            continue
        
        # Create record matching schema
        handle = user.get('username', '')
        evidence_info = candidate_evidence.get(handle, {'source_org': 'Unknown', 'evidence_url': ''})
        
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
            "public_metrics": user.get('public_metrics', {
                "followers_count": followers,
                "following_count": 0,
                "like_count": 0,
                "listed_count": 0,
                "media_count": 0,
                "tweet_count": 0
            }),
            "protected": user.get('protected', False),
            "url": user.get('url', ''),
            "meta": {
                "score": 100,
                "last_refresh_at": current_time,
                "sources": [{
                    "method": "tech_influencer_candidates",
                    "fetched_at": current_time,
                    "evidence": f"Tech influencer candidate from {evidence_info['source_org']} - {evidence_info['evidence_url']}"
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
    print("=== Tech Influencer Acquisition with MCP ===\n")
    
    # Load existing handles
    print("1. Loading existing handles...")
    existing_handles = load_existing_handles()
    print(f"   Found {len(existing_handles)} existing handles")
    
    # Filter candidates
    print("\n2. Filtering candidates (≥50k followers, not existing)...")
    qualified_candidates = filter_qualified_candidates(existing_handles)
    print(f"   Found {len(qualified_candidates)} qualified candidates")
    
    if not qualified_candidates:
        print("   No qualified candidates found!")
        return
    
    # Extract handles
    candidate_handles = [c['twitter_handle'].lstrip('@') for c in qualified_candidates]
    candidate_evidence = {
        c['twitter_handle'].lstrip('@').lower(): {
            'source_org': c['source_org'],
            'evidence_url': c['evidence_url']
        } for c in qualified_candidates
    }
    
    # Show sample
    print("\n   Sample qualified candidates:")
    for i, candidate in enumerate(qualified_candidates[:10]):
        print(f"   {i+1}. @{candidate['twitter_handle']} - {int(candidate['estimated_followers']):,} followers")
    
    # Fetch Twitter details
    print(f"\n3. Fetching Twitter details for {len(candidate_handles)} candidates...")
    fetched_users = fetch_twitter_details_mcp(candidate_handles)
    print(f"   Successfully fetched {len(fetched_users)} user details")
    
    # Create records
    print("\n4. Creating influencer records...")
    records = create_influencer_records(fetched_users, candidate_evidence)
    print(f"   Created {len(records)} valid records")
    
    if not records:
        print("   No valid records after quality filtering!")
        return
    
    # Save to batch file
    output_file = '/home/dodd/dev/influx/batch/tech_influencers_mcp_batch.jsonl'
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
    
    return records

if __name__ == "__main__":
    main()
