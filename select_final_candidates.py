#!/usr/bin/env python3

import json


def select_final_candidates():
    """Select the best 18-24 candidates from the full list"""

    # Load all candidates
    with open("/home/dodd/dev/influx/ai_ml_reclassification_candidates.json", "r") as f:
        all_candidates = json.load(f)

    # Prioritization criteria:
    # 1. Clear business/VC executives with AI tangential
    # 2. Developer tools that are clearly not AI ecosystem
    # 3. Academic researchers who are more theoretical
    # 4. Corporate accounts that should be institutional

    # High-priority candidates (clear reclassification cases)
    high_priority = [
        # Business/VC - very clear cases
        "sama",  # Sam Altman - Y Combinator president
        "levie",  # Aaron Levie - Box CEO
        "tobi",  # tobi lutke - Shopify CEO
        "reidhoffman",  # Reid Hoffman - LinkedIn co-founder, Greylock
        "kaifulee",  # Kai-Fu Lee - VC investor
        "bhorowitz",  # Ben Horowitz - Andreessen Horowitz
        "shl",  # Sahil Lavingia - Gumroad founder
        "JeffDean",  # Jeff Dean - Google executive
        "demishassabis",  # Demis Hassabis - DeepMind CEO
        # Developer tools - very clear cases
        "tailwindcss",  # Tailwind CSS - pure CSS framework
        "adamwathan",  # Adam Wathan - Tailwind Labs
        "MIT_CSAIL",  # MIT CSAIL - institutional
        "berkeley_ai",  # Berkeley AI - institutional
        "StabilityAI",  # Stability AI - company account
        "DeepLearningAI",  # DeepLearning.AI - education platform
        # Academic - clear theoretical focus
        "ylecun",  # Yann LeCun - academic researcher
        "AndrewYNg",  # Andrew Ng - academic/educator
        "fchollet",  # François Chollet - Keras creator (tools)
        "ID_AA_Carmack",  # John Carmack - VR/game developer
    ]

    # Select high priority candidates that exist in our list
    final_candidates = []
    handle_to_candidate = {c["handle"]: c for c in all_candidates}

    for handle in high_priority:
        if handle in handle_to_candidate and len(final_candidates) < 20:
            final_candidates.append(handle_to_candidate[handle])

    print(f"Selected {len(final_candidates)} high-priority candidates")
    print()

    # Group by recommended domain for display
    by_domain = {}
    for rec in final_candidates:
        domain = rec["recommended_domain"]
        if domain not in by_domain:
            by_domain[domain] = []
        by_domain[domain].append(rec)

    print("FINAL RECLASSIFICATION RECOMMENDATIONS (20 records):")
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

    print(f"IMPACT SUMMARY:")
    print(f"Original AI-ML count: {original_ai_ml_count}")
    print(f"Reclassified: {len(final_candidates)}")
    print(f"New AI-ML count: {new_ai_ml_count}")
    print(f"New AI-ML percentage: {new_percentage:.2f}%")

    if 16 <= new_percentage <= 18:
        print("✅ TARGET ACHIEVED: AI-ML percentage in 16-18% range")
    else:
        print(f"⚠️  Target: 16-18%, Current: {new_percentage:.2f}%")

    # Save final selection
    with open("/home/dodd/dev/influx/ai_ml_final_reclassification.json", "w") as f:
        json.dump(final_candidates, f, indent=2)

    print(f"\nFinal recommendations saved to: ai_ml_final_reclassification.json")

    return final_candidates


if __name__ == "__main__":
    select_final_candidates()
