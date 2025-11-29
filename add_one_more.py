#!/usr/bin/env python3

import json


def add_one_more_candidate():
    """Add 1 more candidate to get comfortably within 16-18% range"""

    # Load current final candidates
    with open("/home/dodd/dev/influx/ai_ml_final_reclassification.json", "r") as f:
        current_candidates = json.load(f)

    # Load all candidates to choose from
    with open("/home/dodd/dev/influx/ai_ml_reclassification_candidates.json", "r") as f:
        all_candidates = json.load(f)

    # Get handles already selected
    selected_handles = {c["handle"] for c in current_candidates}

    # One more clear case
    one_more_case = "hardmaru"  # AI Research/Art - creative focus, not ecosystem

    # Find this candidate in full list
    handle_to_candidate = {c["handle"]: c for c in all_candidates}

    if one_more_case in handle_to_candidate and one_more_case not in selected_handles:
        additional_candidate = handle_to_candidate[one_more_case]
        final_candidates = current_candidates + [additional_candidate]

        print(f"Added 1 more candidate: @{one_more_case}")
        print(f"Total candidates: {len(final_candidates)}")
        print()

        # Group by recommended domain for display
        by_domain = {}
        for rec in final_candidates:
            domain = rec["recommended_domain"]
            if domain not in by_domain:
                by_domain[domain] = []
            by_domain[domain].append(rec)

        print("FINAL RECLASSIFICATION RECOMMENDATIONS (22 records):")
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

        print(f"FINAL IMPACT SUMMARY:")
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

        print(f"\nFinal recommendations saved to: ai_ml_final_reclassification.json")

        return final_candidates
    else:
        print(f"Candidate @{one_more_case} not found or already selected")
        return current_candidates


if __name__ == "__main__":
    add_one_more_candidate()
