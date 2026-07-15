import re
import pandas as pd
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
import time
import random
import os
import json

# --- Configuration ---
KEYWORDS = [
    # --- AI & Machine Learning ---
    "AI-powered platform",
    "custom LLM deployment",
    "productionize machine learning models",
    "enterprise AI solution suite",
    "artificial intelligence infrastructure",
    "automated workflow automation platform",
    "proprietary AI models",
    
    # --- Snowflake & Data Engineering ---
    "Snowflake Select Partner",
    "Snowflake Premier Partner",
    "modern data stack migration",
    "cloud data warehouse optimization",
    "real-time data pipeline architecture",
    "data orchestration solutions",
    "ETL pipeline engineering services",
    
    # --- Data Analytics & Data Science ---
    "predictive analytics capabilities",
    "advanced analytics consulting group",
    "business intelligence dashboard development",
    "data governance framework implementation",
    "turnkey data science team",
    "fractional data science services",
    
    # --- Landing Page Footprints (Bypasses Blog Aggregators) ---
    "Schedule a Demo",
    "Book a discovery call",
    "Talk to an expert",
    "Request a consultation",
    "Our platform features"
]

NUM_RESULTS_PER_QUERY = 20
OUTPUT_FILE = "apac_tech_startups_data4.xlsx"
SAVE_INTERVAL = 5
MAX_ROWS = 10000

# Unified Location Data (Country -> {City: Region/Province})
RAW_LOCATION_DATA = {
    # "Japan": {
    #     "Tokyo": "Tokyo", "Shinjuku": "Tokyo", "Shibuya": "Tokyo", "Yokohama": "Kanagawa", 
    #     "Kawasaki": "Kanagawa", "Osaka": "Osaka", "Sakai": "Osaka", "Nagoya": "Aichi", 
    #     "Toyota": "Aichi", "Sapporo": "Hokkaido", "Hakodate": "Hokkaido", "Kyoto": "Kyoto", 
    #     "Kobe": "Hyogo", "Himeji": "Hyogo", "Fukuoka": "Fukuoka", "Kitakyushu": "Fukuoka", 
    #     "Hiroshima": "Hiroshima", "Sendai": "Miyagi", "Chiba": "Chiba", "Saitama": "Saitama", 
    #     "Shizuoka": "Shizuoka", "Nagasaki": "Nagasaki", "Naha": "Okinawa"
    # },
    # "South Korea": {
    #     "Seoul": "Seoul", "Busan": "Busan", "Incheon": "Incheon", "Daegu": "Daegu", 
    #     "Daejeon": "Daejeon", "Gwangju": "Gwangju", "Ulsan": "Ulsan", "Suwon": "Gyeonggi", 
    #     "Seongnam": "Gyeonggi", "Goyang": "Gyeonggi", "Yongin": "Gyeonggi", "Bucheon": "Gyeonggi", 
    #     "Cheongju": "North Chungcheong", "Cheonan": "South Chungcheong", "Jeonju": "North Jeolla", 
    #     "Pohang": "North Gyeongsang", "Changwon": "South Gyeongsang", "Jeju City": "Jeju", 
    #     "Seogwipo": "Jeju"
    # },
    "Australia": {
        # "Sydney": "New South Wales", "Newcastle": "New South Wales", "Wollongong": "New South Wales",
        "Melbourne": "Victoria", "Geelong": "Victoria", "Ballarat": "Victoria",
        "Brisbane": "Queensland", "Gold Coast": "Queensland", "Cairns": "Queensland", "Townsville": "Queensland",
        "Perth": "Western Australia", "Fremantle": "Western Australia",
        "Adelaide": "South Australia", "Hobart": "Tasmania", "Launceston": "Tasmania",
        "Canberra": "Australian Capital Territory", "Darwin": "Northern Territory", "Alice Springs": "Northern Territory"
    },
    "New Zealand": {
        "Auckland": "Auckland", "Wellington": "Wellington", "Lower Hutt": "Wellington",
        "Christchurch": "Canterbury", "Hamilton": "Waikato", "Tauranga": "Bay of Plenty",
        "Napier": "Hawke's Bay", "Hastings": "Hawke's Bay", "Dunedin": "Otago",
        "Palmerston North": "Manawatu-Whanganui", "Nelson": "Nelson",
        "Rotorua": "Bay of Plenty", "New Plymouth": "Taranaki", "Whangarei": "Northland"
    },
    "Singapore": {
        "Singapore": "Central Region", "Marina Bay": "Central Region", "Orchard": "Central Region",
        "Tampines": "East Region", "Changi": "East Region", "Bedok": "East Region",
        "Woodlands": "North Region", "Yishun": "North Region",
        "Hougang": "North-East Region", "Punggol": "North-East Region",
        "Jurong": "West Region", "Clementi": "West Region", "Tuas": "West Region"
    },
    "Malaysia": {
        "Kuala Lumpur": "Kuala Lumpur", "Putrajaya": "Putrajaya",
        "George Town": "Penang", "Bayan Lepas": "Penang", "Butterworth": "Penang",
        "Johor Bahru": "Johor", "Batu Pahat": "Johor",
        "Shah Alam": "Selangor", "Petaling Jaya": "Selangor", "Subang Jaya": "Selangor", "Klang": "Selangor",
        "Ipoh": "Perak", "Taiping": "Perak",
        "Malacca City": "Malacca", "Seremban": "Negeri Sembilan",
        "Kuantan": "Pahang", "Kuala Terengganu": "Terengganu", "Kota Bharu": "Kelantan",
        "Alor Setar": "Kedah", "Kota Kinabalu": "Sabah", "Sandakan": "Sabah",
        "Kuching": "Sarawak", "Miri": "Sarawak"
    },
    "Thailand": {
        "Bangkok": "Bangkok", "Chiang Mai": "Chiang Mai", "Chiang Rai": "Chiang Rai",
        "Phuket": "Phuket", "Patong": "Phuket", "Pattaya": "Chonburi", "Chonburi": "Chonburi",
        "Hat Yai": "Songkhla", "Songkhla": "Songkhla",
        "Nakhon Ratchasima": "Nakhon Ratchasima", "Korat": "Nakhon Ratchasima",
        "Khon Kaen": "Khon Kaen", "Udon Thani": "Udon Thani",
        "Surat Thani": "Surat Thani", "Koh Samui": "Surat Thani",
        "Nonthaburi": "Nonthaburi", "Pak Kret": "Nonthaburi",
        "Hua Hin": "Prachuap Khiri Khan", "Ayutthaya": "Ayutthaya", "Krabi": "Krabi"
    },
    "Philippines": {
        "Manila": "Metro Manila", "Quezon City": "Metro Manila", "Makati": "Metro Manila",
        "Taguig": "Metro Manila", "Pasig": "Metro Manila", "Pasay": "Metro Manila",
        "Cebu City": "Cebu", "Mandaue": "Cebu", "Lapu-Lapu": "Cebu",
        "Davao City": "Davao del Sur", "Bacoor": "Cavite", "Dasmarinas": "Cavite",
        "Santa Rosa": "Laguna", "Calamba": "Laguna", "Batangas City": "Batangas", "Lipa": "Batangas",
        "Antipolo": "Rizal", "Malolos": "Bulacan", "Angeles City": "Pampanga", "San Fernando": "Pampanga",
        "Iloilo City": "Iloilo", "Bacolod": "Negros Occidental", "Baguio": "Benguet", 
        "Zamboanga City": "Zamboanga del Sur", "Cagayan de Oro": "Misamis Oriental"
    },
    "Cambodia": {
        "Phnom Penh": "Phnom Penh", "Siem Reap": "Siem Reap", "Battambang": "Battambang",
        "Sihanoukville": "Preah Sihanouk", "Kampong Cham": "Kampong Cham",
        "Kampot": "Kampot", "Kep": "Kep", "Ta Khmau": "Kandal",
        "Poipet": "Banteay Meanchey", "Sisophon": "Banteay Meanchey"
    },
    "Vietnam": {
        "Hanoi": "Hanoi", "Ho Chi Minh City": "Ho Chi Minh City", "Saigon": "Ho Chi Minh City",
        "Da Nang": "Da Nang", "Hai Phong": "Hai Phong", "Can Tho": "Can Tho",
        "Hoi An": "Quang Nam", "Tam Ky": "Quang Nam", "Nha Trang": "Khanh Hoa", "Cam Ranh": "Khanh Hoa",
        "Hue": "Thua Thien Hue", "Da Lat": "Lam Dong", "Ha Long": "Quang Ninh", "Bien Hoa": "Dong Nai",
        "Thu Dau Mot": "Binh Duong", "Di An": "Binh Duong", "Vung Tau": "Ba Ria-Vung Tau", 
        "Ba Ria": "Ba Ria-Vung Tau", "Sa Pa": "Lao Cai"
    },
    "Myanmar": {
        "Yangon": "Yangon", "Rangoon": "Yangon", "Mandalay": "Mandalay", "Bagan": "Mandalay",
        "Naypyidaw": "Naypyidaw", "Bago": "Bago", "Taungoo": "Bago",
        "Taunggyi": "Shan", "Lashio": "Shan", "Pathein": "Ayeyarwady", "Mawlamyine": "Mon",
        "Monywa": "Sagaing", "Sagaing": "Sagaing", "Magway": "Magway", "Pakokku": "Magway",
        "Myitkyina": "Kachin", "Hpa-An": "Kayin", "Sittwe": "Rakhine"
    },
    "Bangladesh": {
        "Dhaka": "Dhaka", "Gazipur": "Dhaka", "Narayanganj": "Dhaka", "Faridpur": "Dhaka",
        "Chittagong": "Chittagong", "Cox's Bazar": "Chittagong", "Comilla": "Chittagong",
        "Rajshahi": "Rajshahi", "Bogra": "Rajshahi", "Pabna": "Rajshahi",
        "Khulna": "Khulna", "Jessore": "Khulna", "Kushtia": "Khulna",
        "Barisal": "Barisal", "Sylhet": "Sylhet", "Rangpur": "Rangpur", "Dinajpur": "Rangpur",
        "Mymensingh": "Mymensingh", "Jamalpur": "Mymensingh"
    },
    "Sri Lanka": {
        "Colombo": "Western", "Gampaha": "Western", "Negombo": "Western", "Sri Jayawardenepura Kotte": "Western",
        "Kandy": "Central", "Matale": "Central", "Nuwara Eliya": "Central",
        "Galle": "Southern", "Matara": "Southern", "Hambantota": "Southern",
        "Jaffna": "Northern", "Vavuniya": "Northern",
        "Trincomalee": "Eastern", "Batticaloa": "Eastern",
        "Kurunegala": "North Western", "Puttalam": "North Western",
        "Anuradhapura": "North Central", "Polonnaruwa": "North Central",
        "Badulla": "Uva", "Monaragala": "Uva",
        "Ratnapura": "Sabaragamuwa", "Kegalle": "Sabaragamuwa"
    },
    "Nepal": {
        "Kathmandu": "Bagmati", "Lalitpur": "Bagmati", "Bhaktapur": "Bagmati", "Hetauda": "Bagmati", "Bharatpur": "Bagmati",
        "Pokhara": "Gandaki", "Biratnagar": "Koshi", "Dharan": "Koshi", "Itahari": "Koshi",
        "Janakpur": "Madhesh", "Birgunj": "Madhesh", "Butwal": "Lumbini", "Siddharthanagar": "Lumbini", "Nepalgunj": "Lumbini",
        "Birendranagar": "Karnali", "Dhangadhi": "Sudurpashchim", "Bhimdatta": "Sudurpashchim"
    },
    "Bhutan": {
        "Thimphu": "Thimphu", "Phuentsholing": "Chukha", "Paro": "Paro", "Punakha": "Punakha",
        "Gelephu": "Sarpang", "Samdrup Jongkhar": "Samdrup Jongkhar", "Samtse": "Samtse",
        "Wangdue Phodrang": "Wangdue Phodrang", "Trongsa": "Trongsa", "Jakar": "Bumthang",
        "Mongar": "Mongar", "Trashigang": "Trashigang"
    }
}

# Flatten the hierarchical dictionary into a list of location objects for easy iteration
TARGET_LOCATIONS = []
for country, cities in RAW_LOCATION_DATA.items():
    for city, region in cities.items():
        TARGET_LOCATIONS.append({"city": city, "region": region, "country": country})

# Hostnames to skip
BLOCKED_DOMAINS = {
    'wikipedia.org', 'wikimedia.org', 'fandom.com', 'justdial.com', 'indiamart.com', 'clutch.co', 
    'yellowpages.com', 'yelp.com', 'designrush.com', 'goodfirms.co', 'sortlist.com', 'agencyspotter.com',
    'themanifest.com', 'expertise.com', 'upcity.com', 'fitsmallbusiness.com', 'top10seos.com', 'agencyvista.com', 
    'businessofapps.com', 'g2.com', 'trustpilot.com', 'glassdoor.com', 'glassdoor.co.in', 'sulekha.com',
    'facebook.com', 'instagram.com', 'twitter.com', 'x.com', 'reddit.com', 'quora.com', 'pinterest.com', 
    'tumblr.com', 'youtube.com', 'youtu.be', 'tiktok.com', 'snapchat.com', 'threads.net', 'linkedin.com',
    'medium.com', 'substack.com', 'blogspot.com', 'wordpress.com', 'wordpress.org', 'blogger.com', 'dev.to', 
    'hashnode.com', 'hashnode.dev', 'notion.site', 'forbes.com', 'inc.com', 'entrepreneur.com', 
    'businessinsider.com', 'yourstory.com', 'inc42.com', 'livemint.com', 'economictimes.indiatimes.com',
    'timesofindia.indiatimes.com', 'indiatimes.com', 'ndtv.com', 'hindustantimes.com', 'indianexpress.com', 
    'thehindu.com', 'moneycontrol.com', 'bloomberg.com', 'reuters.com', 'cnbc.com', 'bbc.com', 'bbc.co.uk', 
    'theguardian.com', 'techcrunch.com', 'mashable.com', 'wired.com', 'thenextweb.com', 'gadgets360.com',
    'hubspot.com', 'semrush.com', 'ahrefs.com', 'mailchimp.com', 'hootsuite.com', 'sproutsocial.com', 
    'buffer.com', 'neilpatel.com', 'moz.com', 'wordstream.com', 'shopify.com', 'shopify.in', 'bigcommerce.com', 
    'wix.com', 'squarespace.com', 'godaddy.com', 'webflow.com', 'canva.com', 'amazon.com', 'amazon.in', 
    'flipkart.com', 'ebay.com', 'etsy.com', 'meesho.com', 'snapdeal.com', 'indeed.com', 'indeed.co.in', 
    'naukri.com', 'monster.com', 'monsterindia.com', 'shine.com', 'freshersworld.com', 'foundit.in', 
    'cutshort.io', 'angel.co', 'wellfound.com', 'apna.co', 'workindia.in', 'udemy.com', 'coursera.org', 
    'edx.org', 'simplilearn.com', 'upgrad.com', 'skillshare.com', 'google.com', 'google.co.in', 
    'sites.google.com', 'docs.google.com', 'drive.google.com', 'play.google.com', 'prnewswire.com', 
    'businesswire.com', 'einpresswire.com', 'openpr.com','startus-insights.com', 'japan-dev.com', 'explodingtopics.com', 'tracxn.com', 
    'crunchbase.com', 'pitchbook.com', 'dealroom.co', 'builtin.com', 'ycombinator.com',
    'failory.com', 'startupblink.com', 'welcometothejungle.com', 'wellfound.com', 'angellist.com'
}

BLOCKED_TLDS = ('.gov', '.gov.in', '.edu', '.edu.in', '.ac.in', '.nic.in', '.mil', '.go.jp', '.or.jp', '.gov.au')

# Aggressively block paths that indicate a blog post, list, or directory
BLOCKED_PATH_PATTERNS = (
    'top-10', 'top-20', 'top-50', 'top-100', '/list-of', '/listicle', '/blog/', 
    '/news/', '/article/', '/innovators-guide/', '/companies/', '/startups/location', 
    'best-', 'top-', 'guide-', 'directory'
)

def is_blocked_url(url):
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url.lower())
        host = parsed.netloc
        if host.startswith('www.'):
            host = host[4:]
        path = parsed.path
    except Exception:
        return False, ''
    if not host:
        return False, ''
    for tld in BLOCKED_TLDS:
        if host.endswith(tld):
            return True, f'blocked TLD ({tld})'
    for d in BLOCKED_DOMAINS:
        if host == d or host.endswith('.' + d):
            return True, f'blocked domain ({d})'
    for p in BLOCKED_PATH_PATTERNS:
        if p in path:
            return True, f'listicle path ({p})'
    return False, ''

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.1.2 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0',
]

SKIP_EMPTY_ROWS = True

def fetch_url(url, timeout=15, retries=2):
    last_err = None
    for attempt in range(retries + 1):
        headers = {
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-IN,en-US;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
        }
        try:
            with requests.Session() as s:
                s.headers.update(headers)
                resp = s.get(url, timeout=timeout, allow_redirects=True)
                if resp.text and len(resp.text) > 200:
                    return resp.text
                last_err = f"status={resp.status_code} len={len(resp.text)}"
        except requests.RequestException as e:
            last_err = type(e).__name__
        if attempt < retries:
            time.sleep(random.uniform(0.8, 1.6))
    print(f"  fetch failed: {url} ({last_err})")
    return None

def extract_json_ld(soup):
    scripts = soup.find_all('script', type='application/ld+json')
    data = {}
    for s in scripts:
        try:
            jd = json.loads(s.string)
            if isinstance(jd, list):
                for item in jd:
                    if isinstance(item, dict) and item.get('@type'):
                        data.update(item)
            elif isinstance(jd, dict):
                data.update(jd)
        except Exception:
            continue
    return data

JUNK_EMAIL_SUFFIXES = ('.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp', '.css', '.js', '.woff', '.ttf')
JUNK_EMAIL_LOCALS = {'example', 'youremail', 'your-email', 'name', 'email', 'test', 'sample'}

def decode_cf_email(hex_str):
    try:
        key = int(hex_str[:2], 16)
        return ''.join(chr(int(hex_str[i:i+2], 16) ^ key) for i in range(2, len(hex_str), 2))
    except Exception:
        return None

def deobfuscate(text):
    t = text
    t = re.sub(r'\s*[\[\(\{]\s*at\s*[\]\)\}]\s*', '@', t, flags=re.I)
    t = re.sub(r'\s+at\s+', '@', t)
    t = re.sub(r'\s*[\[\(\{]\s*dot\s*[\]\)\}]\s*', '.', t, flags=re.I)
    t = re.sub(r'\s+dot\s+', '.', t)
    return t

def harvest_emails(text):
    found = re.findall(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}', text)
    cleaned = []
    seen = set()
    for e in found:
        e = e.strip('.').lower()
        local, _, domain = e.partition('@')
        if local in JUNK_EMAIL_LOCALS: continue
        if any(domain.endswith(s) for s in JUNK_EMAIL_SUFFIXES): continue
        if domain.endswith(('.png', '.jpg', '.gif')) or '@2x' in e or '@3x' in e: continue
        if e in seen: continue
        seen.add(e)
        cleaned.append(e)
    return cleaned

def harvest_phones(text):
    # Added basic international tolerance for standard digits
    patterns = [
        r'\+?\d{1,4}?[\s\-]?\(?\d{1,3}?\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}', 
        r'\b0\d{2,4}[\s\-]\d{3,4}[\s\-]?\d{3,4}\b',
        r'\b1[\s\-]?800[\s\-]?\d{2,4}[\s\-]?\d{3,4}\b',
    ]
    found = []
    for p in patterns:
        found += re.findall(p, text)
    cleaned = []
    seen = set()
    for ph in found:
        digits = re.sub(r'\D', '', ph)
        if 7 <= len(digits) <= 15 and digits not in seen:
            seen.add(digits)
            cleaned.append(ph.strip())
    return cleaned

def extract_from_soup(soup):
    emails, phones = [], []
    for a in soup.find_all('a', href=True):
        href = a['href'].strip()
        if href.lower().startswith('mailto:'):
            addr = href[7:].split('?')[0].strip()
            if '@' in addr:
                emails.append(addr)
        elif href.lower().startswith('tel:'):
            phones.append(href[4:].strip())
    for el in soup.select('[data-cfemail]'):
        decoded = decode_cf_email(el.get('data-cfemail', ''))
        if decoded and '@' in decoded:
            emails.append(decoded)
    return emails, phones

def extract_contact_info(url):
    info = {
        'Company Name': 'N/A', 'Website': url, 'Emails': 'N/A', 'Phones': 'N/A',
        'Address': 'N/A', 'All Contacts Raw': 'N/A'
    }
    diag = {'Company Name': [], 'Emails': [], 'Phones': [], 'Address': [], 'pages_crawled': 0, 'fetch_error': None}

    html = fetch_url(url)
    if not html:
        diag['fetch_error'] = 'homepage fetch failed'
        return info, diag

    soup = BeautifulSoup(html, 'html.parser')
    text = soup.get_text(separator=' ', strip=True)
    diag['pages_crawled'] = 1

    all_emails, all_phones = [], []

    e, p = extract_from_soup(soup)
    if e: diag['Emails'].append(f"mailto/cfemail x{len(e)}")
    if p: diag['Phones'].append(f"tel: href x{len(p)}")
    all_emails += e
    all_phones += p

    jd = extract_json_ld(soup)
    if jd:
        name = jd.get('name') or jd.get('legalName') or jd.get('alternateName')
        if name:
            info['Company Name'] = name if isinstance(name, str) else str(name)
            diag['Company Name'].append('JSON-LD')
        if isinstance(jd.get('email'), str):
            all_emails.append(jd['email']); diag['Emails'].append('JSON-LD email')
        if isinstance(jd.get('telephone'), str):
            all_phones.append(jd['telephone']); diag['Phones'].append('JSON-LD telephone')
        cps = jd.get('contactPoint')
        if cps:
            cps = cps if isinstance(cps, list) else [cps]
            cp_e = cp_p = 0
            for cp in cps:
                if isinstance(cp, dict):
                    if cp.get('email'): all_emails.append(cp['email']); cp_e += 1
                    if cp.get('telephone'): all_phones.append(cp['telephone']); cp_p += 1
            if cp_e: diag['Emails'].append(f'JSON-LD contactPoint x{cp_e}')
            if cp_p: diag['Phones'].append(f'JSON-LD contactPoint x{cp_p}')
        address_obj = jd.get('address')
        if isinstance(address_obj, dict):
            parts = [address_obj.get(k, '') for k in ('streetAddress', 'addressLocality', 'addressRegion', 'postalCode')]
            addr = ', '.join([str(p) for p in parts if p])
            if addr:
                info['Address'] = addr
                diag['Address'].append('JSON-LD')

    # 3. Title fallback for company name
    if info['Company Name'] == 'N/A':
        title = soup.title.string.strip() if soup.title and soup.title.string else ''
        if title:
            # Reject titles that look like articles/lists
            junk_title_words = ['top', 'best', 'guide', 'startups in', 'companies in', 'list of']
            if not any(junk in title.lower() for junk in junk_title_words):
                info['Company Name'] = title.split('|')[0].split('-')[0].strip()[:120]
                diag['Company Name'].append('<title>')
            else:
                diag['Company Name'].append('<title> rejected (looked like an article)')

    contact_paths = [
        '/contact', '/contact-us', '/contactus', '/contact-info', '/about', '/about-us',
        '/get-in-touch', '/getintouch', '/reach-us', '/reachus', '/connect', '/connect-with-us', 
        '/talk-to-us', '/say-hello',
    ]
    discovered = set()
    for a in soup.find_all('a', href=True):
        label = (a.get_text() or '').strip().lower()
        href = a['href']
        if any(kw in label for kw in ('contact', 'reach us', 'get in touch', 'connect with')):
            if href.startswith('/'): discovered.add(url.rstrip('/') + href)
            elif href.startswith('http') and url.split('/')[2] in href: discovered.add(href)
    for p in contact_paths:
        discovered.add(url.rstrip('/') + p)

    contact_texts = [text]
    sub_emails = sub_phones = 0
    for try_url in list(discovered)[:8]:
        chtml = fetch_url(try_url)
        if not chtml: continue
        diag['pages_crawled'] += 1
        csoup = BeautifulSoup(chtml, 'html.parser')
        ce, cp = extract_from_soup(csoup)
        sub_emails += len(ce)
        sub_phones += len(cp)
        all_emails += ce
        all_phones += cp
        contact_texts.append(csoup.get_text(separator=' ', strip=True))
    if sub_emails: diag['Emails'].append(f'contact-page mailto x{sub_emails}')
    if sub_phones: diag['Phones'].append(f'contact-page tel: x{sub_phones}')

    combined = ' '.join(contact_texts)
    combined_deobf = deobfuscate(combined)

    regex_e = harvest_emails(combined_deobf)
    regex_p = harvest_phones(combined)
    if regex_e: diag['Emails'].append(f'text regex x{len(regex_e)}')
    if regex_p: diag['Phones'].append(f'text regex x{len(regex_p)}')
    all_emails += regex_e
    all_phones += regex_p

    emails_final = list(dict.fromkeys(e.lower() for e in all_emails if e and '@' in e))
    emails_final = [e for e in emails_final if not any(e.endswith(s) for s in JUNK_EMAIL_SUFFIXES)]
    if emails_final:
        info['Emails'] = ', '.join(emails_final)

    phones_final = []
    seen_digits = set()
    for ph in all_phones:
        digits = re.sub(r'\D', '', str(ph))
        if 7 <= len(digits) <= 15 and digits not in seen_digits:
            seen_digits.add(digits)
            phones_final.append(str(ph).strip())
    if phones_final:
        info['Phones'] = ', '.join(phones_final)

    if info['Address'] == 'N/A':
        addr_match = re.search(r'([A-Za-z0-9\-\/,\s]+(?:Address|address|ADDR|Address:)[\s:\n]*([A-Za-z0-9\-\/,\s]+))', combined)
        if addr_match:
            info['Address'] = addr_match.group(0)
            diag['Address'].append('"Address:" keyword in text')
        else:
            pincode_match = re.search(r'\b\d{4,6}\b', combined) # Broadened slightly for international postal codes
            if pincode_match:
                start = max(0, pincode_match.start() - 200)
                info['Address'] = combined[start:pincode_match.end()+10]
                diag['Address'].append('postal-code proximity heuristic')

    info['All Contacts Raw'] = combined[:2000]
    return info, diag

def log_row(info, diag):
    print(f"  -> {info['Website']}")
    if diag.get('fetch_error'):
        print(f"     [SKIP] {diag['fetch_error']}")
        return
    print(f"     pages crawled: {diag.get('pages_crawled', 0)}")
    for field in ('Company Name', 'Emails', 'Phones', 'Address'):
        val = info.get(field, 'N/A')
        sources = diag.get(field, [])
        if val and val != 'N/A':
            short = val if len(str(val)) <= 100 else str(val)[:97] + '...'
            src = ', '.join(sources) if sources else 'extracted'
            print(f"     [OK ] {field}: {short}  <-- {src}")
        else:
            print(f"     [MISS] {field}: missing or obfuscated")

def sanitize_url(u):
    if not u.startswith('http'):
        return 'http://' + u
    return u

def load_existing(output_file):
    if not os.path.exists(output_file):
        return [], set(), set()
    try:
        df = pd.read_excel(output_file)
    except Exception as e:
        print(f"Could not read existing {output_file} ({e}); starting fresh.")
        return [], set(), set()
    results = df.to_dict(orient='records')
    seen_urls = set(str(u) for u in df.get('Website', []) if u and str(u) != 'nan')
    done_queries = set(str(q) for q in df.get('Source Query', []) if q and str(q) != 'nan')
    print(f"Resuming: loaded {len(results)} existing rows, {len(seen_urls)} known URLs, "
          f"{len(done_queries)} completed queries.")
    return results, seen_urls, done_queries

def save_results(results, output_file):
    try:
        pd.DataFrame(results).to_excel(output_file, index=False)
    except Exception as e:
        print(f"Save failed: {e}")

def main():
    results, seen, done_queries = load_existing(OUTPUT_FILE)
    total = len(results)
    start_total = total

    if MAX_ROWS and total >= MAX_ROWS:
        print(f"Already have {total} rows (>= MAX_ROWS={MAX_ROWS}). Nothing to do.")
        return

    print(f"Starting scraper. Target: {MAX_ROWS or 'unlimited'} rows. "
          f"Current: {total}. Save every {SAVE_INTERVAL} rows.")

    try:
        # Loop dynamically through our flattened dictionary of locations
        for location_data in TARGET_LOCATIONS:
            city = location_data['city']
            region = location_data['region']
            country = location_data['country']

            for kw in KEYWORDS:
                # Appending country dynamically ensures DDG narrows the focus properly
                query = f'"{kw}" "{city}" -listicle -directory -"top 10" -"best"'
                
                if query in done_queries:
                    continue
                
                print(f"Searching ({total}/{MAX_ROWS or '∞'}): {query}")
                try:
                    hits = DDGS().text(query, max_results=NUM_RESULTS_PER_QUERY)
                    
                    # Convert generator to list safely to check if it's empty
                    hit_list = list(hits) if hits else []
                    
                    for hit in hit_list:
                        url = hit.get('href') if isinstance(hit, dict) else None
                        if not url or url in seen:
                            continue
                        
                        blocked, why = is_blocked_url(url)
                        if blocked:
                            print(f"  [FILTER] {url}  ({why})")
                            seen.add(url)
                            continue
                        
                        seen.add(url)
                        site = sanitize_url(url)
                        data, diag = extract_contact_info(site)
                        log_row(data, diag)

                        if SKIP_EMPTY_ROWS:
                            useful = [data.get(k) for k in ('Company Name', 'Emails', 'Phones', 'Address')]
                            if all(v in (None, 'N/A', '') for v in useful):
                                print(f"     [DROP] row not saved (all fields N/A)")
                                continue

                        row = {
                            'Company Name': data.get('Company Name', 'N/A'),
                            'Website': data.get('Website', site),
                            'Emails': data.get('Emails', 'N/A'),
                            'Phones': data.get('Phones', 'N/A'),
                            'Address': data.get('Address', 'N/A'),
                            'City': city,
                            'Region': region,
                            'Country': country,
                            'All Contacts Raw': data.get('All Contacts Raw', ''),
                            'Source Query': query
                        }
                        results.append(row)
                        total += 1

                        if total % SAVE_INTERVAL == 0:
                            save_results(results, OUTPUT_FILE)
                            print(f"Saved {total} rows to {OUTPUT_FILE}")

                        if MAX_ROWS and total >= MAX_ROWS:
                            save_results(results, OUTPUT_FILE)
                            print(f"Reached MAX_ROWS={MAX_ROWS}. Stopping.")
                            return

                        time.sleep(random.uniform(1.0, 2.0))

                    done_queries.add(query)

                except Exception as e:
                    print(f"Search error or rate limit: {e}")
                    if results:
                        save_results(results, OUTPUT_FILE)
                    time.sleep(120)

                time.sleep(random.uniform(3, 8))

    except KeyboardInterrupt:
        print("\nInterrupted by user. Saving progress...")
    finally:
        save_results(results, OUTPUT_FILE)
        print(f"Finished. Total rows: {total} (added {total - start_total} this run). "
              f"Saved to {OUTPUT_FILE}")

if __name__ == '__main__':
    main()