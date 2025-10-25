import requests
from bs4 import BeautifulSoup
import re
import csv
import json
import time

# List of GitHub usernames to scrape
usernames = ['octocat', 'torvalds', 'gaearon','navinreddy20','hiteshchoudhary','AM5hubh']  # Example usernames

# Headers to mimic a browser
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Regex patterns for email and phone
email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
phone_pattern = r'\b\d{10}\b'  # Simple 10-digit phone number

# Function to extract contact info from text
def extract_contacts(text):
    emails = re.findall(email_pattern, text)
    phones = re.findall(phone_pattern, text)
    return list(set(emails)), list(set(phones))  # Unique

# List to store data
data = []

for username in usernames:
    url = f'https://github.com/{username}'
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find bio or profile info
        bio_elem = soup.find('div', class_='p-note user-profile-bio mb-3 js-user-profile-bio')
        bio_text = bio_elem.get_text(strip=True) if bio_elem else ''
        
        # Extract location
        location_elem = soup.find('span', class_='p-label')
        location = location_elem.get_text(strip=True) if location_elem and 'location' in location_elem.get('class', []) else ''
        
        # Extract company
        company_elem = soup.find('span', class_='p-org')
        company = company_elem.get_text(strip=True) if company_elem else ''
        
        # Extract social links
        social_links = []
        link_elems = soup.find_all('a', class_='Link--primary')
        for link in link_elems:
            href = link.get('href')
            if href and ('twitter.com' in href or 'linkedin.com' in href or 'facebook.com' in href):
                social_links.append(href)
        
        # Also check for email in profile
        email_elem = soup.find('a', href=re.compile(r'mailto:'))
        email_from_link = email_elem.get_text(strip=True) if email_elem else ''
        
        # Combine texts
        full_text = bio_text + ' ' + email_from_link
        
        emails, phones = extract_contacts(full_text)
        
        profile_data = {
            'username': username,
            'emails': emails,
            'phones': phones,
            'bio': bio_text,
            'location': location,
            'company': company,
            'social_links': social_links
        }
        data.append(profile_data)
        
        print(f'Scraped {username}: {len(emails)} emails, {len(phones)} phones, Location: {location}, Company: {company}, Social Links: {len(social_links)}')
        
        # Delay to be ethical
        time.sleep(1)
        
    except requests.RequestException as e:
        print(f'Error scraping {username}: {e}')
        data.append({
            'username': username,
            'emails': [],
            'phones': [],
            'bio': '',
            'location': '',
            'company': '',
            'social_links': []
        })

# Write to CSV
with open('../data/scraped_contacts.csv', 'w', newline='', encoding='utf-8') as csvfile:
    fieldnames = ['username', 'emails', 'phones', 'bio', 'location', 'company', 'social_links']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    for row in data:
        writer.writerow({
            'username': row['username'],
            'emails': ', '.join(row['emails']),
            'phones': ', '.join(row['phones']),
            'bio': row['bio'],
            'location': row['location'],
            'company': row['company'],
            'social_links': ', '.join(row['social_links'])
        })

# Write to JSON
with open('scraped_contacts.json', 'w', encoding='utf-8') as jsonfile:
    json.dump(data, jsonfile, indent=4)

print('Scraping completed. Data saved to scraped_contacts.csv and scraped_contacts.json')