#!/usr/bin/env python3
"""
Conference Speaker Twitter Harvester
Extracts Twitter handles from conference speaker pages for high-value accounts
"""

import requests
import re
import json
import time
from urllib.parse import urljoin, urlparse
from datetime import datetime

def extract_twitter_handles(text):
    """Extract Twitter handles from text"""
    if not text:
        return []

    # Pattern for @mentions
    mentions = re.findall(r'@(\w{1,15})', text)

    # Pattern for twitter.com URLs
    twitter_urls = re.findall(r'twitter\.com/(\w{1,15})', text)

    # Pattern for x.com URLs
    x_urls = re.findall(r'x\.com/(\w{1,15})', text)

    all_handles = mentions + twitter_urls + x_urls

    # Filter out common false positives
    exclude = ['gmail', 'yahoo', 'hotmail', 'outlook', 'email', 'contact', 'support', 'help', 'www']
    handles = [h for h in all_handles if h.lower() not in exclude and len(h) > 2]

    return list(set(handles))

def fetch_speakers_from_url(url):
    """Fetch speakers from a conference URL"""
    print(f"Fetching speakers from: {url}")

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code != 200:
            print(f"Failed to fetch: {response.status_code}")
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        speakers = []

        # Look for speaker sections
        speaker_selectors = [
            '.speaker', '.speakers', '.keynote-speaker',
            '[class*="speaker"]', '[class*="Speaker"]',
            '.event-speaker', '.person', '.faculty',
            'article', '.card', '.profile'
        ]

        found_elements = []
        for selector in speaker_selectors:
            elements = soup.select(selector)
            if elements:
                print(f"Found {len(elements)} elements with selector: {selector}")
                found_elements.extend(elements)

        # If no structured elements, look for patterns
        if not found_elements:
            # Look for h2/h3/h4 headings that might be speaker names
            headings = soup.find_all(['h2', 'h3', 'h4'])
            for heading in headings:
                text = heading.get_text(strip=True)
                if text and len(text.split()) <= 4:  # Likely a name
                    parent = heading.parent
                    if parent:
                        found_elements.append(parent)

        # Extract speaker info
        for element in found_elements:
            # Try to find name
            name_elem = element.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            if not name_elem:
                name_elem = element.find('strong') or element.find('b')

            name = name_elem.get_text(strip=True) if name_elem else ""

            # Extract all text for bio
            bio = element.get_text(strip=True)

            # Extract Twitter handles
            handles = extract_twitter_handles(str(element) + " " + bio)

            if name and handles:
                for handle in handles:
                    speakers.append({
                        'name': name,
                        'handle': handle,
                        'bio': bio[:200],
                        'source': url,
                        'fetched_at': datetime.now().isoformat()
                    })

        # Remove duplicates
        unique_speakers = []
        seen_handles = set()
        for speaker in speakers:
            if speaker['handle'] not in seen_handles:
                unique_speakers.append(speaker)
                seen_handles.add(speaker['handle'])

        print(f"Found {len(unique_speakers)} unique speakers with Twitter handles")
        return unique_speakers

    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []

def main():
    print("Conference Speaker Twitter Harvester")
    print("=" * 50)

    # Upcoming 2025 conferences with speaker pages
    conferences = [
        {
            "name": "TOKEN2049 Singapore 2025",
            "url": "https://www.token2049.com/singapore/speakers",
            "priority": "high"  # Crypto speakers often have high follower counts
        },
        {
            "name": "Google Cloud Next 2025",
            "url": "https://cloud.withgoogle.com/next/25/speakers",
            "priority": "high"
        },
        {
            "name": "KubeCon North America 2025",
            "url": "https://events.linuxfoundation.org/kubecon-cloudnativecon-north-america/program/speakers/",
            "priority": "medium"
        },
        {
            "name": "AWS re:Invent 2025",
            "url": "https://reinvent.awsevents.com/",
            "priority": "high"  # Note: Speaker page may not be up yet
        }
    ]

    all_speakers = []

    for conf in conferences:
        print(f"\n{'='*20} {conf['name']} {'='*20}")
        speakers = fetch_speakers_from_url(conf['url'])

        if speakers:
            # Save to file
            filename = f"conference_speakers_{conf['name'].lower().replace(' ', '_').replace('/', '_')}.json"
            with open(filename, 'w') as f:
                json.dump(speakers, f, indent=2, ensure_ascii=False)
            print(f"Saved {len(speakers)} speakers to {filename}")

            # Create preview of top handles
            print("\nTop speakers found:")
            for i, speaker in enumerate(speakers[:5]):
                print(f"  {i+1}. {speaker['name']} (@{speaker['handle']})")

            all_speakers.extend(speakers)
        else:
            print("No speakers found")

        # Rate limiting
        time.sleep(2)

    print(f"\n{'='*50}")
    print(f"Total speakers found across all conferences: {len(all_speakers)}")

    # Create consolidated report
    if all_speakers:
        # Sort by name
        all_speakers.sort(key=lambda x: x['name'].lower())

        # Save consolidated list
        with open('all_conference_speakers_2025.json', 'w') as f:
            json.dump(all_speakers, f, indent=2, ensure_ascii=False)

        # Create summary report
        with open('conference_harvesting_report.md', 'w') as f:
            f.write("# Conference Speaker Harvesting Report\n\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d')}\n")
            f.write(f"Total Speakers Found: {len(all_speakers)}\n\n")

            f.write("## Conferences Processed\n\n")
            for conf in conferences:
                count = len([s for s in all_speakers if conf['url'] in s['source']])
                f.write(f"- **{conf['name']}**: {count} speakers\n")

            f.write("\n## Next Steps\n\n")
            f.write("1. Use Twitter API to fetch follower counts for all handles\n")
            f.write("2. Filter accounts with >50k followers\n")
            f.write("3. Verify handles are active and not institutional\n")
            f.write("4. Merge qualified accounts into main dataset\n")

            f.write("\n## Sample High-Value Handles\n\n")
            f.write("| Name | Handle | Source |\n")
            f.write("|------|--------|--------|\n")

            for speaker in all_speakers[:10]:
                f.write(f"| {speaker['name']} | @{speaker['handle']} | {speaker['name'].split()[0]} |\n")

        print("\nFiles created:")
        print("- all_conference_speakers_2025.json (consolidated list)")
        print("- conference_harvesting_report.md (summary report)")

        print("\nRecommendation: Use Twitter API to fetch follower counts and filter for accounts >50k followers")

if __name__ == "__main__":
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        print("Error: BeautifulSoup4 is required. Install with: pip install beautifulsoup4")
        exit(1)

    main()