#!/usr/bin/env python3
"""
GitHub Organization Member Twitter Harvester
Extracts Twitter usernames from GitHub organization members with high follower counts
"""

import requests
import json
import time
from datetime import datetime

class GitHubOrgHarvester:
    def __init__(self, token=None):
        """Initialize with GitHub token for higher rate limits"""
        self.token = token
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'influx-harvest/1.0'
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
        self.base_url = 'https://api.github.com'

    def get_org_members(self, org, min_followers=100):
        """Get members of a GitHub organization with minimum followers"""
        print(f"Fetching members of {org} with >{min_followers} followers...")

        # Search for users in organization with followers filter
        search_url = f"{self.base_url}/search/users"
        params = {
            'q': f'org:{org} followers:>{min_followers}',
            'per_page': 100,
            'sort': 'followers',
            'order': 'desc'
        }

        all_members = []
        page = 1

        while True:
            params['page'] = page
            response = requests.get(search_url, headers=self.headers, params=params)

            if response.status_code != 200:
                print(f"Error searching users: {response.status_code}")
                break

            data = response.json()
            users = data.get('items', [])

            if not users:
                break

            all_members.extend(users)
            print(f"  Found {len(users)} users on page {page}")

            # Check if we got all results
            if len(users) < params['per_page']:
                break

            page += 1
            time.sleep(1)  # Rate limiting

        return all_members

    def get_user_details(self, username):
        """Get detailed user info including Twitter username"""
        url = f"{self.base_url}/users/{username}"
        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            return None

        return response.json()

    def harvest_organization(self, org, min_followers=100):
        """Harvest Twitter usernames from organization members"""
        members = self.get_org_members(org, min_followers)
        print(f"\nFound {len(members)} members with >{min_followers} followers")

        results = []
        twitter_found = 0

        for member in members:
            # Get detailed profile
            details = self.get_user_details(member['login'])
            if not details:
                continue

            # Extract Twitter username
            twitter_username = details.get('twitter_username')
            if twitter_username:
                twitter_found += 1
                results.append({
                    'github_username': details['login'],
                    'twitter_username': twitter_username,
                    'name': details['name'] or details['login'],
                    'github_followers': details['followers'],
                    'bio': details['bio'] or '',
                    'company': details['company'] or '',
                    'location': details['location'] or '',
                    'org': org
                })
                print(f"  ✓ @{details['login']} → @{twitter_username}")

            time.sleep(0.5)  # Rate limiting

        print(f"\nTwitter usernames found: {twitter_found}/{len(members)}")
        return results

def main():
    print("GitHub Organization Member Twitter Harvester")
    print("=" * 50)

    # High-value tech organizations with active Twitter communities
    organizations = [
        {"name": "microsoft", "priority": "high", "min_followers": 500},
        {"name": "google", "priority": "high", "min_followers": 500},
        {"name": "facebook", "priority": "high", "min_followers": 500},
        {"name": "apple", "priority": "high", "min_followers": 500},
        {"name": "netflix", "priority": "medium", "min_followers": 100},
        {"name": "spotify", "priority": "medium", "min_followers": 100},
        {"name": "airbnb", "priority": "medium", "min_followers": 100},
        {"name": "uber", "priority": "medium", "min_followers": 100},
        {"name": "stripe", "priority": "high", "min_followers": 100},
        {"name": "shopify", "priority": "high", "min_followers": 100},
        {"name": "github", "priority": "high", "min_followers": 1000},
        {"name": "docker", "priority": "high", "min_followers": 100},
        {"name": "hashicorp", "priority": "high", "min_followers": 100},
        {"name": "kubernetes", "priority": "high", "min_followers": 100},
        {"name": "tensorflow", "priority": "high", "min_followers": 100},
        {"name": "pytorch", "priority": "high", "min_followers": 100},
        {"name": "electron", "priority": "medium", "min_followers": 100},
        {"name": "nodejs", "priority": "high", "min_followers": 100},
        {"name": "rust-lang", "priority": "high", "min_followers": 100},
        {"name": "golang", "priority": "high", "min_followers": 100},
        # OpenAI and related AI orgs
        {"name": "openai", "priority": "high", "min_followers": 100},
        {"name": "huggingface", "priority": "high", "min_followers": 100},
        {"name": "anthropic", "priority": "high", "min_followers": 100},
        # Crypto/Web3 orgs
        {"name": "ethereum", "priority": "high", "min_followers": 100},
        {"name": "bitcoin", "priority": "medium", "min_followers": 100},
        {"name": "solana", "priority": "high", "min_followers": 100},
    ]

    harvester = GitHubOrgHarvester()
    all_results = []

    # Process organizations
    for org_info in organizations:
        org = org_info['name']
        min_followers = org_info['min_followers']

        print(f"\n{'='*20} {org.upper()} ({org_info['priority']}) {'='*20}")

        results = harvester.harvest_organization(org, min_followers)

        if results:
            # Save per-org results
            filename = f"github_{org}_twitter_users.json"
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            print(f"Saved {len(results)} Twitter users to {filename}")

            all_results.extend(results)

        # Rate limiting between orgs
        time.sleep(2)

    # Create consolidated report
    print(f"\n{'='*50}")
    print(f"TOTAL TWITTER USERS FOUND: {len(all_results)}")

    if all_results:
        # Save consolidated file
        with open('github_org_twitter_users_all.json', 'w') as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)

        # Create summary by organization
        org_summary = {}
        for user in all_results:
            org = user['org']
            if org not in org_summary:
                org_summary[org] = 0
            org_summary[org] += 1

        # Create report
        with open('github_harvesting_report.md', 'w') as f:
            f.write("# GitHub Organization Twitter Harvester Report\n\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d')}\n")
            f.write(f"Total Twitter Users Found: {len(all_results)}\n\n")

            f.write("## Results by Organization\n\n")
            f.write("| Organization | Twitter Users |\n")
            f.write("|-------------|---------------|\n")

            for org, count in sorted(org_summary.items(), key=lambda x: x[1], reverse=True):
                f.write(f"| {org} | {count} |\n")

            f.write("\n## Sample High-Value Users\n\n")
            f.write("| GitHub | Twitter | Name | Company |\n")
            f.write("|-------|--------|------|----------|\n")

            # Sort by GitHub followers and show top 20
            sorted_users = sorted(all_results, key=lambda x: x['github_followers'], reverse=True)
            for user in sorted_users[:20]:
                f.write(f"| @{user['github_username']} | @{user['twitter_username']} | {user['name']} | {user['company']} |\n")

            f.write("\n## Next Steps\n\n")
            f.write("1. Use Twitter API to fetch follower counts for all Twitter usernames\n")
            f.write("2. Filter for accounts with >50k followers\n")
            f.write("3. Verify accounts are not institutional\n")
            f.write("4. Merge qualified accounts into main dataset\n")

        print("\nFiles created:")
        print("- github_org_twitter_users_all.json (all results)")
        print("- github_harvesting_report.md (summary report)")
        print("- Individual org files in current directory")

if __name__ == "__main__":
    main()