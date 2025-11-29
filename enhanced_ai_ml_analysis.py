#!/usr/bin/env python3
"""
Enhanced Domain Rebalancing Analysis - Phase 1
Identify AI-ML records based on broader influence and impact areas
"""

import json
import sys
from collections import defaultdict


def enhanced_ai_ml_analysis():
    """Enhanced analysis of AI-ML records for strategic reclassification"""

    # Load dataset
    ai_ml_records = []
    with open("/home/dodd/dev/influx/data/release/influx-latest.jsonl", "r") as f:
        for line in f:
            record = json.loads(line.strip())
            if (
                record.get("domain_consolidation", {}).get("new_domain")
                == "ai-ml-ecosystem"
            ):
                ai_ml_records.append(record)

    print(f"Analyzing {len(ai_ml_records)} AI-ML ecosystem records")

    # Strategic candidates based on influence areas
    strategic_candidates = {"climate-tech": [], "health-tech": []}

    # Analyze each record for cross-domain potential
    for record in ai_ml_records:
        name = record.get("name", "")
        handle = record.get("handle", "")
        description = record.get("description", "")
        original_domain = record.get("domain_consolidation", {}).get(
            "original_domain", ""
        )
        followers = record.get("followers_count", 0)

        # Strategic assessment based on actual influence
        climate_candidate = False
        health_candidate = False
        rationale = ""

        # Climate-tech strategic candidates
        if any(
            indicator in description.lower()
            for indicator in [
                "sustainability",
                "environment",
                "climate",
                "energy",
                "green",
                "earth",
                "planet",
                "renewable",
                "clean tech",
                "emissions",
            ]
        ):
            climate_candidate = True
            rationale = "Environmental focus in description"

        # Health-tech strategic candidates
        elif any(
            indicator in description.lower()
            for indicator in [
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
            ]
        ):
            health_candidate = True
            rationale = "Health/medical focus in description"

        # Strategic reclassification based on broader impact
        elif "policy" in description.lower() and "institute" in description.lower():
            # Policy institutes with broad societal impact
            if followers > 50000:  # Significant influence
                health_candidate = True
                rationale = "Policy institute with health/society impact"

        elif "ethics" in description.lower() and followers > 100000:
            # AI ethics researchers with broad societal implications
            health_candidate = True
            rationale = "AI ethics with health/society implications"

        elif "data science" in description.lower() and followers > 200000:
            # Data science with broad applications
            if "biology" in description.lower() or "medical" in description.lower():
                health_candidate = True
                rationale = "Data science with health applications"

        # Add to appropriate category
        candidate_info = {
            "id": record["id"],
            "handle": handle,
            "name": name,
            "followers": followers,
            "original_domain": original_domain,
            "description": description,
            "rationale": rationale,
        }

        if climate_candidate:
            strategic_candidates["climate-tech"].append(candidate_info)
        elif health_candidate:
            strategic_candidates["health-tech"].append(candidate_info)

    # Sort by followers (influence)
    for domain in strategic_candidates:
        strategic_candidates[domain].sort(key=lambda x: x["followers"], reverse=True)

    # Display results
    print("\n=== STRATEGIC RECLASSIFICATION CANDIDATES ===\n")

    for domain, candidates in strategic_candidates.items():
        print(f"=== {domain.upper()} CANDIDATES ===")
        print(f"Found {len(candidates)} strategic candidates")
        print()

        for i, candidate in enumerate(candidates[:8], 1):  # Top 8 per domain
            print(f"{i}. {candidate['name']} (@{candidate['handle']})")
            print(f"   Followers: {candidate['followers']:,}")
            print(f"   Original: {candidate['original_domain']}")
            print(f"   Rationale: {candidate['rationale']}")
            print(f"   Description: {candidate['description'][:120]}...")
            print()

    # Generate final recommendations
    print("=== FINAL RECLASSIFICATION RECOMMENDATIONS ===")
    print("Target: Reduce AI-ML from 65 to ~57 records (8 records)")
    print("Goal: Restore portfolio balance to 15-18% AI-ML")
    print()

    # Select top candidates
    climate_recs = strategic_candidates["climate-tech"][:4]  # Need 4 for climate
    health_recs = strategic_candidates["health-tech"][:4]  # Need 4 for health

    print("RECOMMENDED RECLASSIFICATIONS:")
    print("\nCLIMATE-TECH (+4 records):")
    for candidate in climate_recs:
        print(
            f"  • {candidate['name']} (@{candidate['handle']}) - {candidate['followers']:,} followers"
        )
        print(f"    {candidate['rationale']}")

    print("\nHEALTH-TECH (+4 records):")
    for candidate in health_recs:
        print(
            f"  • {candidate['name']} (@{candidate['handle']}) - {candidate['followers']:,} followers"
        )
        print(f"    {candidate['rationale']}")

    total_recs = len(climate_recs) + len(health_recs)
    print(f"\nTotal recommended: {total_recs} records")
    print(
        f"AI-ML after reclassification: {65 - total_recs} records ({((65 - total_recs) / 406 * 100):.1f}%)"
    )
    print(
        f"Climate-tech after reclassification: {8 + len(climate_recs)} records ({((8 + len(climate_recs)) / 406 * 100):.1f}%)"
    )
    print(
        f"Health-tech after reclassification: {22 + len(health_recs)} records ({((22 + len(health_recs)) / 406 * 100):.1f}%)"
    )

    return climate_recs, health_recs


if __name__ == "__main__":
    enhanced_ai_ml_analysis()
