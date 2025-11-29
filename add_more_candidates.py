#!/usr/bin/env python3

import json


def add_additional_candidates():
    """Add 2-4 more candidates to reach target range"""

    # Load current final candidates
    with open("/home/dodd/dev/influx/ai_ml_final_reclassification.json", "r") as f:
        current_candidates = json.load(f)

    # Load all candidates to choose from
    with open("/home/dodd/dev/influx/ai_ml_reclassification_candidates.json", "r") as f:
        all_candidates = json.load(f)

    # Get handles already selected
    selected_handles = {c["handle"] for c in current_candidates}

    # Additional clear cases not yet selected
    additional_clear_cases = [
        "gdb",  # Greg Brockman - infrastructure/tools focus
        "AravSrinivas",  # Aravind Srinivas - search tech with AI features
        "DrJimFan",  # Jim Fan - research/education, not ecosystem
        "johnmaeda",  # John Maeda - design focus, AI secondary
    ]

    # Find these candidates in the full list
    handle_to_candidate = {c["handle"]: c for c in all_candidates}
    additional_candidates = []

    for handle in additional_clear_cases:
        if handle in handle_to_candidate and handle not in selected_handles:
            additional_candidates.append(handle_to_candidate[handle])
            if len(additional_candidates) >= 3:  # Add 3 more to reach 21 total
                break

    # Combine with current candidates
    final_candidates = current_candidates + additional_candidates

    print(f"Added {len(additional_candidates)} more candidates")
    print(f"Total candidates: {len(final_candidates)}")
    print()

    # Group by recommended domain for display
    by_domain = {}
    for rec in final_candidates:
        domain = rec["recommended_domain"]
        if domain not in by_domain:
            by_domain[domain] = []
        by_domain[domain].append(rec)

    print("UPDATED FINAL RECLASSIFICATION RECOMMENDATIONS:")
    print("=" * 80)

    for domain, recs in by_domain.items():
        print(f"\n{domain.upper()} ({len(recs)} records):")
        print("-" * 40)
        for rec in recs:
            print(
                f"  @{rec['handle']} ({rec['name']}) - {rec['followers_count']:,} followers"
            )
            print(f"    Rationale: {rec['rationale']}")
            print()

    # Calculate impact
    original_ai_ml_count = 88
    new_ai_ml_count = original_ai_ml_count - len(final_candidates)
    new_percentage = new_ai_ml_count / 372 * 100

    print(f"UPDATED IMPACT SUMMARY:")
    print(f"Original AI-ML count: {original_ai_ml_count}")
    print(f"Reclassified: {len(final_candidates)}")
    print(f"New AI-ML count: {new_ai_ml_count}")
    print(f"New AI-ML percentage: {new_percentage:.2f}%")

    if 16 <= new_percentage <= 18:
        print("✅ TARGET ACHIEVED: AI-ML percentage in 16-18% range")
    else:
        print(f"⚠️  Target: 16-18%, Current: {new_percentage:.2f}%")

    # Save updated final selection
    with open("/home/dodd/dev/influx/ai_ml_final_reclassification.json", "w") as f:
        json.dump(final_candidates, f, indent=2)

    print(
        f"\nUpdated final recommendations saved to: ai_ml_final_reclassification.json"
    )

    return final_candidates


if __name__ == "__main__":
    add_additional_candidates()
