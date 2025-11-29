#!/usr/bin/env python3

import json
import sys


def extract_ai_ml_records(input_file):
    """Extract all AI-ML ecosystem records and analyze for reclassification"""

    ai_ml_records = []

    with open(input_file, "r") as f:
        for line_num, line in enumerate(f, 1):
            try:
                record = json.loads(line.strip())
                if (
                    record.get("topic_tags")
                    and "ai-ml-ecosystem" in record["topic_tags"]
                ):
                    ai_ml_records.append(
                        {
                            "line_num": line_num,
                            "id": record.get("id"),
                            "handle": record.get("handle"),
                            "name": record.get("name"),
                            "followers_count": record.get("followers_count"),
                            "description": record.get("description", ""),
                            "original_domain": record.get(
                                "domain_consolidation", {}
                            ).get("original_domain", ""),
                            "new_domain": record.get("domain_consolidation", {}).get(
                                "new_domain", ""
                            ),
                            "confidence": record.get("domain_consolidation", {}).get(
                                "consolidation_confidence", 0
                            ),
                        }
                    )
            except json.JSONDecodeError:
                continue

    return ai_ml_records


def analyze_for_reclassification(records):
    """Analyze AI-ML records and recommend reclassification"""

    recommendations = []

    # Business/VC executives with AI mentions
    business_vc_patterns = [
        (
            "levie",
            "Aaron Levie",
            "business-vc",
            "Box CEO - tech executive, AI is secondary to cloud storage business",
        ),
        (
            "reidhoffman",
            "Reid Hoffman",
            "business-vc",
            "LinkedIn co-founder, Greylock partner - VC with AI investments",
        ),
        (
            "bhorowitz",
            "Ben Horowitz",
            "business-vc",
            "Andreessen Horowitz co-founder - VC with AI portfolio focus",
        ),
        (
            "paulg",
            "Paul Graham",
            "business-vc",
            "Y Combinator co-founder - VC/incubator, AI tangential",
        ),
        (
            "kaifulee",
            "Kai-Fu Lee",
            "business-vc",
            "Sinovation Ventures CEO - VC investor in AI, not core AI researcher",
        ),
    ]

    # Developer tools with AI features
    dev_tools_patterns = [
        (
            "rakyll",
            "Jaana Dogan",
            "developer-tools",
            "Google developer advocate - developer tools, AI tangential",
        ),
        (
            "gdb",
            "Greg Brockman",
            "developer-tools",
            "OpenAI president but more infrastructure/tools focused",
        ),
        (
            "ID_AA_Carmack",
            "John Carmack",
            "developer-tools",
            "VR/game developer, AI is secondary focus",
        ),
    ]

    # Research with tangential AI
    research_patterns = [
        (
            "fchollet",
            "François Chollet",
            "developer-tools",
            "Keras creator - developer tools/frameworks",
        ),
        (
            "geoffreyhinton",
            "Geoffrey Hinton",
            "developer-tools",
            "Academic researcher, more theoretical than applied AI",
        ),
        (
            "ilyasut",
            "Ilya Sutskever",
            "developer-tools",
            "OpenAI co-founder but research-focused",
        ),
    ]

    # Generic tech with AI features
    generic_tech_patterns = [
        (
            "AravSrinivas",
            "Aravind Srinivas",
            "developer-tools",
            "Perplexity CEO - search tech with AI features",
        ),
        (
            "TivadarDanka",
            "Tivadar Danka",
            "developer-tools",
            "Math educator using AI tools - education focus",
        ),
        (
            "KirkDBorne",
            "Kirk Borne",
            "developer-tools",
            "Data science evangelist - broader than just AI",
        ),
    ]

    all_patterns = (
        business_vc_patterns
        + dev_tools_patterns
        + research_patterns
        + generic_tech_patterns
    )

    for record in records:
        handle = record["handle"]
        name = record["name"]

        for pattern_handle, pattern_name, target_domain, rationale in all_patterns:
            if handle == pattern_handle and name == pattern_name:
                recommendations.append(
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
                break

    return recommendations


def main():
    input_file = "/home/dodd/dev/influx/data/latest/latest.jsonl"

    print("Extracting AI-ML ecosystem records...")
    ai_ml_records = extract_ai_ml_records(input_file)

    print(f"Found {len(ai_ml_records)} AI-ML ecosystem records")
    print(f"Current AI-ML percentage: {len(ai_ml_records) / 372 * 100:.2f}%")
    print()

    print("Analyzing for reclassification candidates...")
    recommendations = analyze_for_reclassification(ai_ml_records)

    print(f"Found {len(recommendations)} reclassification candidates")
    print()

    # Group by recommended domain
    by_domain = {}
    for rec in recommendations:
        domain = rec["recommended_domain"]
        if domain not in by_domain:
            by_domain[domain] = []
        by_domain[domain].append(rec)

    print("RECLASSIFICATION RECOMMENDATIONS:")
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

    print(f"\nSUMMARY:")
    print(f"Total candidates: {len(recommendations)}")
    print(f"New AI-ML count: {len(ai_ml_records) - len(recommendations)}")
    print(
        f"New AI-ML percentage: {(len(ai_ml_records) - len(recommendations)) / 372 * 100:.2f}%"
    )

    # Save recommendations to file
    with open("/home/dodd/dev/influx/ai_ml_reclassification_candidates.json", "w") as f:
        json.dump(recommendations, f, indent=2)

    print(f"\nRecommendations saved to: ai_ml_reclassification_candidates.json")


if __name__ == "__main__":
    main()
