#!/usr/bin/env python3
"""
Domain Rebalancing Analysis - Phase 1
Identify AI-ML records with strong cross-domain alignment for reclassification
"""

import json
import sys
from collections import defaultdict


def analyze_ai_ml_records():
    """Analyze AI-ML records for cross-domain reclassification candidates"""

    # Load the dataset
    ai_ml_records = []
    with open("/home/dodd/dev/influx/data/release/influx-latest.jsonl", "r") as f:
        for line in f:
            record = json.loads(line.strip())
            if (
                record.get("domain_consolidation", {}).get("new_domain")
                == "ai-ml-ecosystem"
            ):
                ai_ml_records.append(record)

    print(f"Found {len(ai_ml_records)} AI-ML ecosystem records")

    # Analyze for cross-domain candidates
    climate_candidates = []
    health_candidates = []

    # Keywords for cross-domain identification
    climate_keywords = [
        "climate",
        "environment",
        "sustainability",
        "energy",
        "carbon",
        "green",
        "renewable",
        "earth",
        "planet",
        "ecology",
        "clean tech",
        "solar",
        "wind",
        "batteries",
        "grid",
        "emissions",
    ]

    health_keywords = [
        "health",
        "medical",
        "healthcare",
        "medicine",
        "clinical",
        "hospital",
        "pharma",
        "biotech",
        "genomics",
        "diagnosis",
        "treatment",
        "drug",
        "biology",
        "bioinformatics",
        "medical research",
        "health tech",
    ]

    for record in ai_ml_records:
        name = record.get("name", "").lower()
        handle = record.get("handle", "").lower()
        description = record.get("description", "").lower()
        original_domain = (
            record.get("domain_consolidation", {}).get("original_domain", "").lower()
        )

        # Combine all text for analysis
        combined_text = f"{name} {handle} {description} {original_domain}"

        # Check for climate alignment
        climate_score = sum(
            1 for keyword in climate_keywords if keyword in combined_text
        )
        if climate_score > 0:
            climate_candidates.append(
                {
                    "id": record["id"],
                    "handle": record["handle"],
                    "name": record["name"],
                    "original_domain": original_domain,
                    "climate_score": climate_score,
                    "description": record.get("description", ""),
                    "followers": record.get("followers_count", 0),
                }
            )

        # Check for health alignment
        health_score = sum(1 for keyword in health_keywords if keyword in combined_text)
        if health_score > 0:
            health_candidates.append(
                {
                    "id": record["id"],
                    "handle": record["handle"],
                    "name": record["name"],
                    "original_domain": original_domain,
                    "health_score": health_score,
                    "description": record.get("description", ""),
                    "followers": record.get("followers_count", 0),
                }
            )

    # Sort candidates by score and followers
    climate_candidates.sort(
        key=lambda x: (x["climate_score"], x["followers"]), reverse=True
    )
    health_candidates.sort(
        key=lambda x: (x["health_score"], x["followers"]), reverse=True
    )

    print(f"\n=== CLIMATE-TECH RECLASSIFICATION CANDIDATES ===")
    print(f"Found {len(climate_candidates)} candidates")
    for i, candidate in enumerate(climate_candidates[:10], 1):
        print(f"{i}. {candidate['name']} (@{candidate['handle']})")
        print(
            f"   Score: {candidate['climate_score']}, Followers: {candidate['followers']:,}"
        )
        print(f"   Original: {candidate['original_domain']}")
        print(f"   Description: {candidate['description'][:100]}...")
        print()

    print(f"\n=== HEALTH-TECH RECLASSIFICATION CANDIDATES ===")
    print(f"Found {len(health_candidates)} candidates")
    for i, candidate in enumerate(health_candidates[:10], 1):
        print(f"{i}. {candidate['name']} (@{candidate['handle']})")
        print(
            f"   Score: {candidate['health_score']}, Followers: {candidate['followers']:,}"
        )
        print(f"   Original: {candidate['original_domain']}")
        print(f"   Description: {candidate['description'][:100]}...")
        print()

    # Generate reclassification recommendations
    print("=== RECLASSIFICATION RECOMMENDATIONS ===")
    print("Target: 6-8 AI-ML records to reclassify")
    print(f"Climate-tech needs: +6-12 records (currently only 8)")
    print(f"Health-tech needs: +9-17 records (currently only 22)")
    print()

    # Select top candidates based on cross-domain alignment
    top_climate = (
        climate_candidates[:3] if len(climate_candidates) >= 3 else climate_candidates
    )
    top_health = (
        health_candidates[:5] if len(health_candidates) >= 5 else health_candidates
    )

    print("RECOMMENDED RECLASSIFICATIONS:")
    for candidate in top_climate:
        print(
            f"  CLIMATE: {candidate['name']} (@{candidate['handle']}) - Score: {candidate['climate_score']}"
        )

    for candidate in top_health:
        print(
            f"  HEALTH: {candidate['name']} (@{candidate['handle']}) - Score: {candidate['health_score']}"
        )

    total_recommended = len(top_climate) + len(top_health)
    print(f"\nTotal recommended: {total_recommended} records")

    return top_climate, top_health


if __name__ == "__main__":
    analyze_ai_ml_records()
