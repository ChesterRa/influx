#!/usr/bin/env python3

import json
import sys


def get_additional_candidates():
    """Identify additional reclassification candidates beyond the initial set"""

    # Additional candidates based on analysis of remaining records
    additional_candidates = [
        # Business/VC with AI tangential
        (
            "sama",
            "Sam Altman",
            "business-vc",
            "Y Combinator president - VC/incubator leader, AI is investment focus",
        ),
        (
            "tobi",
            "tobi lutke",
            "business-vc",
            "Shopify CEO - e-commerce executive, AI is business tool",
        ),
        (
            "shl",
            "Sahil Lavingia",
            "business-vc",
            "Gumroad founder - business tools, AI tangential",
        ),
        # Developer tools and infrastructure
        (
            "tailwindcss",
            "Tailwind CSS",
            "developer-tools",
            "CSS framework - pure developer tools, AI irrelevant",
        ),
        (
            "adamwathan",
            "Adam Wathan",
            "developer-tools",
            "Tailwind Labs founder - developer tools",
        ),
        (
            "svpino",
            "Santiago",
            "developer-tools",
            "ML educator focused on practical implementation",
        ),
        (
            "rasbt",
            "Sebastian Raschka",
            "developer-tools",
            "ML educator/book author - educational tools",
        ),
        ("omarsar0", "elvis", "developer-tools", "NLP/ML educator - educational focus"),
        (
            "jeremyphoward",
            "Jeremy Howard",
            "developer-tools",
            "Fast.ai founder - ML education/tools",
        ),
        # Research/Academic (more theoretical)
        (
            "ylecun",
            "Yann LeCun",
            "developer-tools",
            "Academic researcher - theoretical AI, not applied ecosystem",
        ),
        (
            "AndrewYNg",
            "Andrew Ng",
            "developer-tools",
            "Academic/educator - Coursera, more education than AI ecosystem",
        ),
        (
            "drfeifei",
            "Fei-Fei Li",
            "developer-tools",
            "Academic researcher - Stanford, theoretical focus",
        ),
        (
            "goodfellow_ian",
            "Ian Goodfellow",
            "developer-tools",
            "Academic researcher - GAN inventor, theoretical",
        ),
        (
            "soumithchintala",
            "Soumith Chintala",
            "developer-tools",
            "PyTorch creator - developer tools/framework",
        ),
        # Specialized domains
        (
            "johnmaeda",
            "John Maeda",
            "media",
            "Design + AI - primary focus is design, AI secondary",
        ),
        (
            "hardmaru",
            "hardmaru",
            "media",
            "AI Research/Art - creative/art focus, not core AI ecosystem",
        ),
        (
            "emollick",
            "Ethan Mollick",
            "media",
            "AI/Education Research - academic research, not ecosystem",
        ),
        # Corporate/Enterprise
        (
            "JeffDean",
            "Jeff Dean",
            "business-vc",
            "Google executive - infrastructure leadership, AI is part of broader role",
        ),
        (
            "demishassabis",
            "Demis Hassabis",
            "business-vc",
            "DeepMind CEO - corporate executive, not ecosystem builder",
        ),
        # Organizations that should be in specialized domains
        (
            "MIT_CSAIL",
            "MIT CSAIL",
            "developer-tools",
            "Academic research lab - institutional, not individual ecosystem",
        ),
        (
            "berkeley_ai",
            "Berkeley AI Research",
            "developer-tools",
            "Academic research lab - institutional focus",
        ),
        (
            "StabilityAI",
            "Stability AI",
            "developer-tools",
            "Company account - should be under corporate tools",
        ),
        (
            "DeepLearningAI",
            "DeepLearning.AI",
            "developer-tools",
            "Education platform - learning tools, not ecosystem",
        ),
        (
            "Datasciencectrl",
            "Data Science Central",
            "developer-tools",
            "Community platform - educational/tools focus",
        ),
    ]

    return additional_candidates


def main():
    input_file = "/home/dodd/dev/influx/data/latest/latest.jsonl"

    # Load all AI-ML records
    ai_ml_records = []
    with open(input_file, "r") as f:
        for line in f:
            try:
                record = json.loads(line.strip())
                if (
                    record.get("topic_tags")
                    and "ai-ml-ecosystem" in record["topic_tags"]
                ):
                    ai_ml_records.append(
                        {
                            "id": record.get("id"),
                            "handle": record.get("handle"),
                            "name": record.get("name"),
                            "followers_count": record.get("followers_count"),
                            "description": record.get("description", ""),
                            "original_domain": record.get(
                                "domain_consolidation", {}
                            ).get("original_domain", ""),
                            "confidence": record.get("domain_consolidation", {}).get(
                                "consolidation_confidence", 0
                            ),
                        }
                    )
            except json.JSONDecodeError:
                continue

    # Get additional candidates
    additional_candidates = get_additional_candidates()

    # Find matching records
    additional_recommendations = []
    handle_to_record = {r["handle"]: r for r in ai_ml_records}

    for handle, name, target_domain, rationale in additional_candidates:
        if handle in handle_to_record:
            record = handle_to_record[handle]
            additional_recommendations.append(
                {
                    "id": record["id"],
                    "handle": handle,
                    "name": name,
                    "followers_count": record["followers_count"],
                    "current_domain": "ai-ml-ecosystem",
                    "recommended_domain": target_domain,
                    "original_domain": record["original_domain"],
                    "confidence": record["confidence"],
                    "rationale": rationale,
                }
            )

    print(
        f"Found {len(additional_recommendations)} additional reclassification candidates"
    )
    print()

    # Group by recommended domain
    by_domain = {}
    for rec in additional_recommendations:
        domain = rec["recommended_domain"]
        if domain not in by_domain:
            by_domain[domain] = []
        by_domain[domain].append(rec)

    print("ADDITIONAL RECLASSIFICATION RECOMMENDATIONS:")
    print("=" * 80)

    for domain, recs in by_domain.items():
        print(f"\n{domain.upper()} ({len(recs)} records):")
        print("-" * 40)
        for rec in recs:
            print(
                f"  @{rec['handle']} ({rec['name']}) - {rec['followers_count']:,} followers"
            )
            print(f"    Rationale: {rec['rationale']}")
            print(f"    Original domain: {rec['original_domain']}")
            print()

    # Load previous recommendations
    with open("/home/dodd/dev/influx/ai_ml_reclassification_candidates.json", "r") as f:
        previous_recommendations = json.load(f)

    # Combine all recommendations
    all_recommendations = previous_recommendations + additional_recommendations

    # Remove duplicates (by handle)
    seen_handles = set()
    unique_recommendations = []
    for rec in all_recommendations:
        if rec["handle"] not in seen_handles:
            seen_handles.add(rec["handle"])
            unique_recommendations.append(rec)

    print(f"\nCOMBINED SUMMARY:")
    print(f"Previous candidates: {len(previous_recommendations)}")
    print(f"Additional candidates: {len(additional_recommendations)}")
    print(f"Total unique candidates: {len(unique_recommendations)}")
    print(f"New AI-ML count: {len(ai_ml_records) - len(unique_recommendations)}")
    print(
        f"New AI-ML percentage: {(len(ai_ml_records) - len(unique_recommendations)) / 372 * 100:.2f}%"
    )

    # Save combined recommendations
    with open("/home/dodd/dev/influx/ai_ml_reclassification_candidates.json", "w") as f:
        json.dump(unique_recommendations, f, indent=2)

    print(
        f"\nCombined recommendations saved to: ai_ml_reclassification_candidates.json"
    )

    # Show if we hit the target range
    target_min = 18
    target_max = 24
    if target_min <= len(unique_recommendations) <= target_max:
        print(
            f"✅ TARGET ACHIEVED: {len(unique_recommendations)} candidates (target: {target_min}-{target_max})"
        )
    elif len(unique_recommendations) < target_min:
        print(
            f"❌ BELOW TARGET: {len(unique_recommendations)} candidates (need {target_min - len(unique_recommendations)} more)"
        )
    else:
        print(
            f"⚠️  ABOVE TARGET: {len(unique_recommendations)} candidates (need to remove {len(unique_recommendations) - target_max})"
        )


if __name__ == "__main__":
    main()
