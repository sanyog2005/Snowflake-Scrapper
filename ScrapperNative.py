import os
import re
import time
import random
import pandas as pd
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

# =====================================================================
# 1. CONFIGURATION & TARGET GEOGRAPHIES (With Native Localizations)
# =====================================================================
OUTPUT_FILE = "apac_tech_startups_native_data5.xlsx"
MAX_ROWS = 10000
NUM_RESULTS_PER_QUERY = 50

# Target configuration mapping countries to regional codes and localized keywords
# =====================================================================
# 1. BASE REGIONAL PROFILES (Localized Keywords & Search Environments)
# =====================================================================
COUNTRY_PROFILES = {
    "Japan": {
        "ddg_region": "jp-jp",
        "keywords": [
            '"AIソリューション" "株式会社"',
            '"データ基盤構築" "株式会社"',
            '"機械学習モデル" "株式会社"',
            '"SaaSプラットフォーム" "株式会社"',
            '"Snowflake導入支援"',
            '"デモをリクエストする" "株式会社"'
        ]
    },
    "South Korea": {
        "ddg_region": "kr-kr",
        "keywords": [
            "인공지능 스타트업", "데이터 분석 기업", "클라우드 데이터", 
            "테크 스타트업", "AI-powered platform", "데모 신청", "문의하기"
        ]
    },
    "Australia": {
        "ddg_region": "au-en",
        "keywords": [
            "AI-powered platform", "custom LLM deployment", "Snowflake Select Partner",
            "modern data stack migration", "predictive analytics capabilities", 
            "Schedule a Demo", "Book a discovery call"
        ]
    },
    "New Zealand": {
        "ddg_region": "nz-en",
        "keywords": [
            "AI-powered platform", "custom LLM deployment", "Snowflake Select Partner",
            "modern data stack migration", "predictive analytics capabilities", 
            "Schedule a Demo", "Book a discovery call"
        ]
    },
    "Singapore": {
        "ddg_region": "sg-en",
        "keywords": [
            "AI-powered platform", "custom LLM deployment", "Snowflake Select Partner",
            "modern data stack migration", "predictive analytics capabilities", 
            "Schedule a Demo", "Book a discovery call"
        ]
    },
    "Malaysia": {
        "ddg_region": "my-en",
        "keywords": [
            "AI-powered platform", "custom LLM deployment", "Snowflake Select Partner",
            "modern data stack migration", "predictive analytics capabilities", 
            "Schedule a Demo", "Book a discovery call"
        ]
    },
    "Thailand": {
        "ddg_region": "th-th",
        "keywords": [
            "สตาร์ทอัพ", "ปัญญาประดิษฐ์", "วิเคราะห์ข้อมูล", "công nghệ",
            "AI-powered platform", "ติดต่อเรา", "นัดหมายเพื่อดูเดโม"
        ]
    },
    "Philippines": {
        "ddg_region": "ph-en",
        "keywords": [
            "AI-powered platform", "custom LLM deployment", "Snowflake Select Partner",
            "modern data stack migration", "predictive analytics capabilities", 
            "Schedule a Demo", "Book a discovery call"
        ]
    },
    "Cambodia": {
        "ddg_region": "kh-en",
        "keywords": [
            "công ty khởi nghiệp công nghệ", "AI-powered platform", 
            "Schedule a Demo", "Contact Us"
        ]
    },
    "Vietnam": {
        "ddg_region": "vn-vi",
        "keywords": [
            "công ty khởi nghiệp công nghệ", "trí tuệ nhân tạo", "phân tích dữ liệu",
            "AI-powered platform", "Liên hệ với chúng tôi", "Yêu cầu bản demo"
        ]
    },
    "Myanmar": {
        "ddg_region": "mm-en",
        "keywords": [
            "tech startup", "AI-powered platform", "data analytics", 
            "Schedule a Demo", "Contact Us"
        ]
    },
    "Bangladesh": {
        "ddg_region": "bd-en",
        "keywords": [
            "tech startup", "AI-powered platform", "data science company", 
            "software solutions", "Schedule a Demo"
        ]
    },
    "Sri Lanka": {
        "ddg_region": "lk-en",
        "keywords": [
            "tech startup", "AI-powered platform", "data science company", 
            "software engineering firm", "Schedule a Demo"
        ]
    },
    "Nepal": {
        "ddg_region": "np-en",
        "keywords": [
            "tech startup", "AI-powered platform", "software company", 
            "data analytics", "Contact Us"
        ]
    },
    "Bhutan": {
        "ddg_region": "bt-en",
        "keywords": [
            "tech startup", "IT consulting firm", "software development", 
            "Contact Us"
        ]
    }
}

# =====================================================================
# 2. RAW CITY MAPS (Your Complete Geography Input)
# =====================================================================
CITY_REGISTRY = {
    "Japan": ["Tokyo", "Shinjuku", "Shibuya", "Yokohama", "Kawasaki", "Osaka", "Sakai", "Nagoya", "Toyota", "Sapporo", "Hakodate", "Kyoto", "Kobe", "Himeji", "Fukuoka", "Kitakyushu", "Hiroshima", "Sendai", "Chiba", "Saitama", "Shizuoka", "Nagasaki", "Naha"],
    "South Korea": ["Seoul", "Busan", "Incheon", "Daegu", "Daejeon", "Gwangju", "Ulsan", "Suwon", "Seongnam", "Goyang", "Yongin", "Bucheon", "Cheongju", "Cheonan", "Jeonju", "Pohang", "Changwon", "Jeju City", "Seogwipo"],
    "Australia": ["Sydney", "Newcastle", "Wollongong", "Melbourne", "Geelong", "Ballarat", "Brisbane", "Gold Coast", "Cairns", "Townsville", "Perth", "Fremantle", "Adelaide", "Hobart", "Launceston", "Canberra", "Darwin", "Alice Springs"],
    "New Zealand": ["Auckland", "Wellington", "Lower Hutt", "Christchurch", "Hamilton", "Tauranga", "Napier", "Hastings", "Dunedin", "Palmerston North", "Nelson", "Rotorua", "New Plymouth", "Whangarei"],
    "Singapore": ["Singapore", "Marina Bay", "Orchard", "Tampines", "Changi", "Bedok", "Woodlands", "Yishun", "Hougang", "Punggol", "Jurong", "Clementi", "Tuas"],
    "Malaysia": ["Kuala Lumpur", "Putrajaya", "George Town", "Bayan Lepas", "Butterworth", "Johor Bahru", "Batu Pahat", "Shah Alam", "Petaling Jaya", "Subang Jaya", "Klang", "Ipoh", "Taiping", "Malacca City", "Seremban", "Kuantan", "Kuala Terengganu", "Kota Bharu", "Alor Setar", "Kota Kinabalu", "Sandakan", "Kuching", "Miri"],
    "Thailand": ["Bangkok", "Chiang Mai", "Chiang Rai", "Phuket", "Patong", "Pattaya", "Chonburi", "Hat Yai", "Songkhla", "Nakhon Ratchasima", "Korat", "Khon Kaen", "Udon Thani", "Surat Thani", "Koh Samui", "Nonthaburi", "Pak Kret", "Hua Hin", "Ayutthaya", "Krabi"],
    "Philippines": ["Manila", "Quezon City", "Makati", "Taguig", "Pasig", "Pasay", "Cebu City", "Mandaue", "Lapu-Lapu", "Davao City", "Bacoor", "Dasmarinas", "Santa Rosa", "Calamba", "Batangas City", "Lipa", "Antipolo", "Malolos", "Angeles City", "San Fernando", "Iloilo City", "Bacolod", "Baguio", "Zamboanga City", "Cagayan de Oro"],
    "Cambodia": ["Phnom Penh", "Siem Reap", "Battambang", "Sihanoukville", "Kampong Cham", "Kampot", "Kep", "Ta Khmau", "Poipet", "Sisophon"],
    "Vietnam": ["Hanoi", "Ho Chi Minh City", "Saigon", "Da Nang", "Hai Phong", "Can Tho", "Hoi An", "Tam Ky", "Nha Trang", "Cam Ranh", "Hue", "Da Lat", "Ha Long", "Bien Hoa", "Thu Dau Mot", "Di An", "Vung Tau", "Ba Ria", "Sa Pa"],
    "Myanmar": ["Yangon", "Rangoon", "Mandalay", "Bagan", "Naypyidaw", "Bago", "Taungoo", "Taunggyi", "Lashio", "Pathein", "Mawlamyine", "Monywa", "Sagaing", "Magway", "Pakokku", "Myitkyina", "Hpa-An", "Sittwe"],
    "Bangladesh": ["Dhaka", "Gazipur", "Narayanganj", "Faridpur", "Chittagong", "Cox's Bazar", "Comilla", "Rajshahi", "Bogra", "Pabna", "Khulna", "Jessore", "Kushtia", "Barisal", "Sylhet", "Rangpur", "Dinajpur", "Mymensingh", "Jamalpur"],
    "Sri Lanka": ["Colombo", "Gampaha", "Negombo", "Sri Jayawardenepura Kotte", "Kandy", "Matale", "Nuwara Eliya", "Galle", "Matara", "Hambantota", "Jaffna", "Vavuniya", "Trincomalee", "Batticaloa", "Kurunegala", "Puttalam", "Anuradhapura", "Polonnaruwa", "Badulla", "Monaragala", "Ratnapura", "Kegalle"],
    "Nepal": ["Kathmandu", "Lalitpur", "Bhaktapur", "Hetauda", "Bharatpur", "Pokhara", "Biratnagar", "Dharan", "Itahari", "Janakpur", "Birgunj", "Butwal", "Siddharthanagar", "Nepalgunj", "Birendranagar", "Dhangadhi", "Bhimdatta"],
    "Bhutan": ["Thimphu", "Phuentsholing", "Paro", "Punakha", "Gelephu", "Samdrup Jongkhar", "Samtse", "Wangdue Phodrang", "Trongsa", "Jakar", "Mongar", "Trashigang"]
}

# =====================================================================
# 3. COMPILING DYNAMIC TARGET LOCATIONS
# =====================================================================
TARGET_LOCATIONS = []
for country, cities in CITY_REGISTRY.items():
    profile = COUNTRY_PROFILES.get(country)
    for city in cities:
        TARGET_LOCATIONS.append({
            "city": city,
            "country": country,
            "ddg_region": profile["ddg_region"],
            "keywords": profile["keywords"]
        })

print(f"Engine scaled successfully! Total targeted configurations: {len(TARGET_LOCATIONS)}")
# =====================================================================
# 2. AGGRESSIVE PYTHON-SIDE BLOCKLISTS (Bypasses SEO Directories)
# =====================================================================
BLOCKED_DOMAINS = {
    'startus-insights.com', 'japan-dev.com', 'explodingtopics.com', 'tracxn.com', 
    'crunchbase.com', 'pitchbook.com', 'dealroom.co', 'builtin.com', 'ycombinator.com',
    'failory.com', 'startupblink.com', 'welcometothejungle.com', 'wellfound.com', 
    'angellist.com', 'clutch.co', 'designrush.com', 'seedtable.com', 'smartosc.com',
    'linkedin.com', 'facebook.com', 'twitter.com', 'youtube.com', 'github.com',
    # Existing blocks
    'startus-insights.com', 'japan-dev.com', 'explodingtopics.com', 'tracxn.com', 
    'crunchbase.com', 'pitchbook.com', 'dealroom.co', 'builtin.com', 'ycombinator.com',
    'failory.com', 'startupblink.com', 'welcometothejungle.com', 'wellfound.com', 
    'angellist.com', 'clutch.co', 'designrush.com', 'seedtable.com', 'smartosc.com',
    'linkedin.com', 'facebook.com', 'twitter.com', 'youtube.com', 'github.com',
    # NEW: Asian PR, News, and Blogging platforms
    'prtimes.jp', 'note.com', 'zenn.dev', 'qiita.com', 'thebridge.jp', 'techcrunch.com',
    'forbesjapan.com', 'nikkei.com', 'toyokeizai.net', 'yahoo.co.jp', 'medium.com'
}

BLOCKED_TLDS = ('.gov', '.edu', '.mil', '.go.jp', '.or.jp', '.gov.vn', '.gov.sg','.gov', '.edu', '.mil', '.go.jp', '.or.jp', '.gov.vn', '.gov.sg', '.lg.jp', '.ac.jp')

BLOCKED_PATH_PATTERNS = (
    'top-10', 'top-20', 'top-50', 'top-100', '/list-of', '/listicle', '/blog/', 
    '/news/', '/article/', '/innovators-guide/', '/companies/', '/startups/location', 
    'best-', 'top-', 'guide-', 'directory', '/jobs/', '/careers/'
)

# =====================================================================
# 3. EXTRACTION AND PARSING LOGIC
# =====================================================================
def is_valid_url(url):
    """Filter out known directory aggregators and junk formats."""
    try:
        domain = url.split('//')[-1].split('/')[0].lower()
        if any(d in domain for d in BLOCKED_DOMAINS):
            return False, f"blocked domain ({domain})"
        if url.endswith(BLOCKED_TLDS) or any(tld in domain for tld in BLOCKED_TLDS):
            return False, "blocked regional TLD"
        if any(pattern in url.lower() for pattern in BLOCKED_PATH_PATTERNS):
            return False, "matched an aggressive directory/listicle path pattern"
        return True, "OK"
    except Exception:
        return False, "invalid URL format"

def extract_contact_info(html, url):
    """Parses raw HTML looking for specific landing page fingerprints."""
    soup = BeautifulSoup(html, 'html.parser')
    combined = soup.get_text(" ", strip=True)
    
    info = {
        'Company Name': 'N/A',
        'Emails': 'N/A',
        'Phones': 'N/A',
        'Address': 'N/A'
    }

    # 1. Extraction of Company Name (JSON-LD fallback to Title)
    for json_ld in soup.find_all('script', type='application/ld+json'):
        if json_ld.string and '"Organization"' in json_ld.string:
            match = re.search(r'"name"\s*:\s*"([^"]+)"', json_ld.string)
            if match:
                info['Company Name'] = match.group(1).strip()
                break

    if info['Company Name'] == 'N/A' and soup.title and soup.title.string:
        title = soup.title.string.strip()
        junk_title_words = ['top', 'best', 'guide', 'startups in', 'companies in', 'list of', '최고의', 'おすすめ']
        if not any(junk in title.lower() for junk in junk_title_words):
            info['Company Name'] = title.split('|')[0].split('-')[0].strip()[:120]

    # 2. Email Extraction
    emails = set(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b', combined))
    emails = {e for e in emails if not e.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', 'w3.org'))}
    if emails:
        info['Emails'] = ", ".join(list(emails)[:3])

    # 3. Phone Number Extraction
    phones = set(re.findall(r'\+?\d{1,4}[-.\s]?\(?\d{1,3}\)?[-.\s]?\d{2,4}[-.\s]?\d{2,4}', combined))
    phones = {p.strip() for p in phones if len(re.sub(r'\D', '', p)) >= 8}
    if phones:
        info['Phones'] = ", ".join(list(phones)[:2])

    # 4. Strict Address Extraction (Bypasses verbs like "addressing")
    addr_match = re.search(r'\b(?:Address|Location|HQ|Headquarters|Registered Office|住所|주소)\s*:\s*([A-Za-z0-9#,\.\-\s가-힣一-龠ぁ-ゔァ-ヴー]{15,120})', combined, flags=re.IGNORECASE)
    if addr_match:
        extracted = addr_match.group(1).strip()
        if not re.search(r'\b(addresses|addressing)\b', extracted, flags=re.IGNORECASE):
            info['Address'] = extracted
            
    return info

# =====================================================================
# 4. MAIN EXECUTION ENGINE
# =====================================================================
def main():
    results = []
    processed_urls = set()
    total_added = 0

    # Load existing data if it exists to resume work smoothly
    if os.path.exists(OUTPUT_FILE):
        try:
            df_old = pd.read_excel(OUTPUT_FILE)
            results = df_old.to_dict('records')
            processed_urls = set(df_old['Website'].dropna().tolist())
            total_added = len(results)
            print(f"Resuming: loaded {total_added} existing records.")
        except Exception as e:
            print(f"Error loading backup dataset: {e}. Starting fresh.")

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

    print(f"Starting localized scraper execution. Target: {MAX_ROWS} rows.")

    for loc in TARGET_LOCATIONS:
        city = loc["city"]
        country = loc["country"]
        region_code = loc["ddg_region"]
        
        print(f"\n--- Processing Location: {city}, {country} (Region: {region_code}) ---")
        
        for kw in loc["keywords"]:
            if total_added >= MAX_ROWS:
                break

            # Clean search query targeting local execution without fragile minus operators
            query = f'"{kw}" "{city}"'
            print(f"Searching: {query}")

            try:
                # Instantiating dynamic regional parameters via DuckDuckGo Search API
                with DDGS() as ddgs:
                    hits = list(ddgs.text(query, region=region_code, max_results=NUM_RESULTS_PER_QUERY))
                
                if not hits:
                    print("No records fetched for this query.")
                    continue

                for hit in hits:
                    url = hit.get('href')
                    if not url or url in processed_urls:
                        continue

                    valid, reason = is_valid_url(url)
                    if not valid:
                        print(f"  [FILTERED] {url} -> {reason}")
                        continue

                    print(f"  [OK] Scraping landing page: {url}")
                    processed_urls.add(url)

                    try:
                        resp = requests.get(url, headers=headers, timeout=10, verify=True)
                        if resp.status_code == 200:
                            data = extract_contact_info(resp.text, url)
                            
                            # Synthesize context parameters
                            data['Website'] = url
                            data['City'] = city
                            data['Country'] = country
                            data['Keyword Used'] = kw
                            
                            results.append(data)
                            total_added += 1
                            print(f"    -> Added: {data['Company Name']} | Emails: {data['Emails']}")

                            # Standardized incremental checkpoint saving
                            if total_added % 5 == 0:
                                pd.DataFrame(results).to_excel(OUTPUT_FILE, index=False)
                                print(f"  [CHECKPOINT] Autosaved total of {total_added} entries to file system.")

                        time.sleep(random.uniform(1.5, 3.5))

                    except Exception as scrape_err:
                        print(f"    [HTTP ERROR] Failed parsing {url}: {scrape_err}")
                        continue

            except Exception as search_err:
                print(f"[DDG API ERROR] Rate limit or structural crash: {search_err}")
                print("Enforcing cooling period of 45 seconds...")
                time.sleep(45)
                continue

            print(f"Finished evaluation suite for query: {query}.\n")
            time.sleep(random.uniform(3.0, 6.0))

    # Final Output save routine
    if results:
        pd.DataFrame(results).to_excel(OUTPUT_FILE, index=False)
        print(f"Scrape Complete. Total database records generated: {total_added}")
    else:
        print("Scrape completed with 0 new updates.")

if __name__ == "__main__":
    main()