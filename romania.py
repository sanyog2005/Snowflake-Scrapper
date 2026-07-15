
# import os
# import sys
# import pandas as pd
# from ddgs import DDGS
# import time
# import random

# # Configuration
# OUTPUT_FILE = "snowflake_romania.xlsx"
# SAVE_INTERVAL = 10  
# MAX_RESULTS_PER_ITERATION = 100

# # Your exact targeted countries (Uncomment any countries you want to scrape simultaneously)
# COUNTRIES = {
#     "Romania": ["Bucharest", "Cluj-Napoca", "Timișoara", "Iași", "Constanța", "Craiova", "Brașov",
#                 "Galați", "Oradea", "Ploiești", "Brăila", "Arad", "Pitești", "Bacău", "Sibiu", 
#                 "Târgu Mureș", "Baia Mare", "Buzău", "Satu Mare", "Botoșani", "Suceava", 
#                 "Piatra Neamț", "Drobeta-Turnu Severin", "Focșani", "Târgu Jiu", "Tulcea"],
    
#     # "New Zealand": ["Auckland", "Wellington", "Christchurch","Hamilton"],
#     # "Singapore": ["Singapore"],
#     # "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide", "Canberra", "New South Wales", "Victoria", "Queensland"],
#     # "Thailand": ["Bangkok", "Nonthaburi", "Chiang Mai", "Phuket"],
#     # "Indonesia": ["Jakarta", "Surabaya", "Bandung", "Medan", "Bali"],
#     # "Malaysia": ["Kuala Lumpur", "Penang", "Selangor", "Johor Bahru"],
#     # "Vietnam": ["Ho Chi Minh City", "Hanoi", "Da Nang"],
#     # "South Korea": ["Seoul", "Busan", "Incheon", "Gyeonggi"],
#     # "Japan": ["Tokyo", "Osaka", "Yokohama", "Nagoya", "Kyoto", "Fukuoka"]
# }

# # Refined variations targeting actual snowflake skills
# VARIATIONS = [
#     "Data Engineer",
#     "Snowflake Developer",
#     "SQL Developer",
#     "Database Engineer",
#     "BI Developer"
# ]

# # Baseline international hubs to prevent leaking profiles from US/UK networks
# GLOBAL_EXCLUSIONS = [
#     "united states","india", " ind ", " u.s.", " usa ", " united kingdom", " uk ", 
#     "greater new york", "london area", "silicon valley", "san francisco", "texas"
# ]

# def load_existing_progress():
#     """Loads existing data from the Excel file to prevent duplicate processing."""
#     if os.path.exists(OUTPUT_FILE):
#         try:
#             df = pd.read_excel(OUTPUT_FILE)
#             existing_urls = set(df['LinkedIn URL'].dropna().tolist())
#             existing_leads = df.to_dict(orient='records')
#             print(f"[+] Found existing checkpoint. Loaded {len(existing_leads)} unique links.")
#             return existing_leads, existing_urls
#         except Exception as e:
#             print(f"[!] Found existing file but couldn't read it ({e}). Starting fresh.")
#     return [], set()

# def save_to_excel(leads):
#     """Saves the current list of leads cleanly to an Excel file."""
#     if not leads:
#         return
#     try:
#         df = pd.DataFrame(leads)
#         # Added 'Target City' to the file layout schema
#         columns_order = ['Name', 'Country', 'Target City', 'LinkedIn URL', 'Worked at Snowflake?', 'Snippet']
#         df = df[columns_order]
#         df.to_excel(OUTPUT_FILE, index=False)
#         print(f"\n[~] Auto-saved checkpoint: {len(leads)} rows synced to {OUTPUT_FILE}")
#     except Exception as e:
#         print(f"\n[!] Critical error saving to Excel: {e}")

# def search_snowflake_leads():
#     leads, processed_urls = load_existing_progress()
#     unsaved_counter = 0

#     print("[*] Press Ctrl+C at any time to safely halt and save progress.\n")

#     try:
#         for country, regions in COUNTRIES.items():
#             country_lower = country.lower()
            
#             # Generate a dynamic list of other target country names to use as structural exclusions
#             other_countries = [c.lower() for c in COUNTRIES.keys() if c != country]
            
#             for location in regions:
#                 location_lower = location.lower()
                
#                 for variation in VARIATIONS:
#                     # TIGHTENED QUERY: Combines both the exact location and the parent country inside double quotes
#                     query = f'site:linkedin.com/in/ "{location}" "{country}" "Snowflake" "{variation}"'
#                     print(f"[*] Querying DDGS: [{country.upper()} -> {location.upper()}] | Skill=[{variation.upper()}]")
                    
#                     try:
#                         with DDGS() as ddgs:
#                             # Try native HTML scraping backend first to bypass timeouts
#                             results = ddgs.text(query, max_results=MAX_RESULTS_PER_ITERATION, backend="html")
                            
#                             # Fallback to lite rendering if HTML acts up or returns empty
#                             if not results:
#                                 results = ddgs.text(query, max_results=MAX_RESULTS_PER_ITERATION, backend="lite")
                            
#                             if not results:
#                                 time.sleep(random.uniform(1.5, 3.0))
#                                 continue
                                
#                             new_links = 0
#                             for r in results:
#                                 url = r.get('href', '')
#                                 snippet = r.get('body', '') if r.get('body') else ""
#                                 snippet_lower = snippet.lower()
#                                 title_lower = r.get('title', '').lower() if r.get('title') else ""
                                
#                                 # --------------------------------------------------------
#                                 # STAGE 1: CROSS-BORDER LEAK DEFENSE
#                                 # --------------------------------------------------------
#                                 # 1A: Drop profiles dominated by global hubs (US/UK) if they aren't the primary target
#                                 if country_lower not in ["united states", "usa", "united kingdom", "uk"]:
#                                     if any(ex in snippet_lower or ex in title_lower for ex in GLOBAL_EXCLUSIONS):
#                                         continue
                                
#                                 # 1B: Drop profiles that match one of your OTHER target countries to ensure clean separation
#                                 if any(other_c in snippet_lower or other_c in title_lower for other_c in other_countries):
#                                     continue
                                
#                                 # --------------------------------------------------------
#                                 # STAGE 2: DYNAMIC GEOGRAPHIC VALIDATION
#                                 # --------------------------------------------------------
#                                 # Ensures the profile explicitly features the target city or country contextually
#                                 if (location_lower not in snippet_lower and location_lower not in title_lower) and \
#                                    (country_lower not in snippet_lower and country_lower not in title_lower):
#                                     continue
                                
#                                 # --------------------------------------------------------
#                                 # STAGE 3: SKILL VALIDATION GUARD
#                                 # --------------------------------------------------------
#                                 if "snowflake" not in snippet_lower and "snowflake" not in title_lower:
#                                     continue

#                                 # --------------------------------------------------------
#                                 # STAGE 4: CORPORATE EMPLOYMENT CLASSIFICATION
#                                 # --------------------------------------------------------
#                                 worked_status = "External Practitioner"
#                                 exclusion_words = ["at snowflake", "ex-snowflake", "formerly snowflake", "snowflake corp", "snowflake inc"]
#                                 if any(word in snippet_lower or word in title_lower for word in exclusion_words):
#                                     worked_status = "Worked at Snowflake"
                                
#                                 if "experience:" in snippet_lower:
#                                     experience_section = snippet_lower.split("experience:")[1]
#                                     if "snowflake" in experience_section:
#                                         worked_status = "Worked at Snowflake"
                                
#                                 # Deduping and adding records
#                                 if 'linkedin.com/in/' in url and url not in processed_urls:
#                                     raw_title = r.get('title', 'Unknown Name')
#                                     name = raw_title.split('-')[0].split('|')[0].strip()
                                    
#                                     leads.append({
#                                         'Name': name,
#                                         'Country': country,
#                                         'Target City': location,
#                                         'LinkedIn URL': url,
#                                         'Worked at Snowflake?': worked_status,
#                                         'Snippet': snippet.strip()
#                                     })
#                                     processed_urls.add(url)
#                                     unsaved_counter += 1
#                                     new_links += 1
                                    
#                                     if unsaved_counter >= SAVE_INTERVAL:
#                                         save_to_excel(leads)
#                                         unsaved_counter = 0
                            
#                             if new_links > 0:
#                                 print(f"    [+] Added {new_links} strictly validated profiles for {country}.")
                            
#                             # Anti-throttling pacing delay
#                             time.sleep(random.uniform(3.5, 6.5))  
                                    
#                     except Exception as search_error:
#                         error_msg = str(search_error).lower()
#                         print(f"    [!] Error encountered: {search_error}")
                        
#                         # Extended cool-down if hit with explicit blocks or rate limits
#                         if "time out" in error_msg or "timeout" in error_msg or "refused" in error_msg:
#                             cooldown = random.uniform(120.0, 180.0)
#                             print(f"    [~] Rate limit/timeout block. Cooling down for {int(cooldown)}s...")
#                             time.sleep(cooldown)
#                         else:
#                             time.sleep(random.uniform(15.0, 30.0))
#                         continue

#             if unsaved_counter > 0:
#                 save_to_excel(leads)
#                 unsaved_counter = 0
                
#         print(f"\n[+] Processing complete! Total verified records saved: {len(leads)}")

#     except KeyboardInterrupt:
#         print(("\n" + "="*50))
#         print("[!] Execution halted by user. Emergency saving profiles...")
#         save_to_excel(leads)
#         print("="*50)
#         sys.exit(0)

# if __name__ == "__main__":
#     search_snowflake_leads()


import os
import sys
import pandas as pd
from ddgs import DDGS
import time
import random

# Configuration
OUTPUT_FILE = "snowflake_romania.xlsx"
SAVE_INTERVAL = 10  
MAX_RESULTS_PER_ITERATION = 100

# Your exact targeted countries
COUNTRIES = {
    "Romania": ["Bucharest", "Cluj-Napoca", "Timișoara", "Iași", "Constanța", "Craiova", "Brașov",
                "Galați", "Oradea", "Ploiești", "Brăila", "Arad", "Pitești", "Bacău", "Sibiu", 
                "Târgu Mureș", "Baia Mare", "Buzău", "Satu Mare", "Botoșani", "Suceava", 
                "Piatra Neamț", "Drobeta-Turnu Severin", "Focșani", "Târgu Jiu", "Tulcea"],
    
    # "New Zealand": ["Auckland", "Wellington", "Christchurch","Hamilton"],
    # "Singapore": ["Singapore"],
    # "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide", "Canberra", "New South Wales", "Victoria", "Queensland"],
    # "Thailand": ["Bangkok", "Nonthaburi", "Chiang Mai", "Phuket"],
    # "Indonesia": ["Jakarta", "Surabaya", "Bandung", "Medan", "Bali"],
    # "Malaysia": ["Kuala Lumpur", "Penang", "Selangor", "Johor Bahru"],
    # "Vietnam": ["Ho Chi Minh City", "Hanoi", "Da Nang"],
    # "South Korea": ["Seoul", "Busan", "Incheon", "Gyeonggi"],
    # "Japan": ["Tokyo", "Osaka", "Yokohama", "Nagoya", "Kyoto", "Fukuoka"]
}

VARIATIONS = [
    "Data Engineer",
    "Snowflake Developer",
    "SQL Developer",
    "Database Engineer",
    "BI Developer"
]

GLOBAL_EXCLUSIONS = [
    "united states", " u.s.", " usa ", " united kingdom", " uk ", 
    "greater new york", "london area", "silicon valley", "san francisco", "texas"
]

def load_existing_progress():
    """Loads existing data from the Excel file to prevent duplicate processing."""
    if os.path.exists(OUTPUT_FILE):
        try:
            df = pd.read_excel(OUTPUT_FILE)
            existing_urls = set(df['LinkedIn URL'].dropna().tolist())
            existing_leads = df.to_dict(orient='records')
            print(f"[+] Found existing checkpoint. Loaded {len(existing_leads)} unique links.")
            return existing_leads, existing_urls
        except Exception as e:
            print(f"[!] Found existing file but couldn't read it ({e}). Starting fresh.")
    return [], set()

def save_to_excel(leads):
    """Saves the current list of leads cleanly to an Excel file."""
    if not leads:
        return
    try:
        df = pd.DataFrame(leads)
        columns_order = ['Name', 'Country', 'Target City', 'LinkedIn URL', 'Worked at Snowflake?', 'Snippet']
        df = df[columns_order]
        df.to_excel(OUTPUT_FILE, index=False)
        print(f"\n[~] Auto-saved checkpoint: {len(leads)} rows synced to {OUTPUT_FILE}")
    except Exception as e:
        print(f"\n[!] Critical error saving to Excel: {e}")

def search_snowflake_leads():
    leads, processed_urls = load_existing_progress()
    unsaved_counter = 0

    print("[*] Press Ctrl+C at any time to safely halt and save progress.\n")

    try:
        for country, regions in COUNTRIES.items():
            country_lower = country.lower()
            other_countries = [c.lower() for c in COUNTRIES.keys() if c != country]
            
            for location in regions:
                location_lower = location.lower()
                
                for variation in VARIATIONS:
                    query = f'site:linkedin.com/in/ "{location}" "{country}" "Snowflake" "{variation}"'
                    print(f"[*] Querying DDGS: [{country.upper()} -> {location.upper()}] | Skill=[{variation.upper()}]")
                    
                    try:
                        with DDGS() as ddgs:
                            results = ddgs.text(query, max_results=MAX_RESULTS_PER_ITERATION, backend="html")
                            if not results:
                                results = ddgs.text(query, max_results=MAX_RESULTS_PER_ITERATION, backend="lite")
                            
                            if not results:
                                time.sleep(random.uniform(1.5, 3.0))
                                continue
                                
                            new_links = 0
                            for r in results:
                                url = r.get('href', '')
                                snippet = r.get('body', '') if r.get('body') else ""
                                snippet_lower = snippet.lower()
                                title_lower = r.get('title', '').lower() if r.get('title') else ""
                                
                                # --------------------------------------------------------
                                # STAGE 1: CROSS-BORDER LEAK DEFENSE
                                # --------------------------------------------------------
                                if country_lower not in ["united states", "usa", "united kingdom", "uk"]:
                                    if any(ex in snippet_lower or ex in title_lower for ex in GLOBAL_EXCLUSIONS):
                                        continue
                                if any(other_c in snippet_lower or other_c in title_lower for other_c in other_countries):
                                    continue
                                
                                # --------------------------------------------------------
                                # STAGE 2: ADVANCED NOISE PATTERN EXCLUSION FILTER
                                # --------------------------------------------------------
                                recruiter_signals = ["please share the profile", "share the profile to", "@hyreu", "duration :", "onsite location", "sourcing it talent", "screened candidates", "talent acquisition specialist", "hr intern"]
                                corporate_signals = ["plans to scale", "scale operations", "turnover", "b2b financing", "open innovation platforms", "million revenue", "€"]
                                localization_signals = ["bahasa polandia", "bahasa portugis", "bahasa romania", "polski (bahasa", "português (bahasa"]
                                idiom_signals = ["special snowflake"]
                                
                                all_noise_signals = recruiter_signals + corporate_signals + localization_signals + idiom_signals
                                
                                # SAFEKEEPING RULE: If an explicit noise phrase is detected...
                                if any(noise in snippet_lower for noise in all_noise_signals):
                                    # ...Double-verify if this is a real profile layout by verifying
                                    # that BOTH the city/country and Snowflake exist cleanly in the text strings.
                                    # If they are absent or just part of a sidebar ad list, skip it.
                                    has_valid_location = (location_lower in title_lower or location_lower in snippet_lower) or (country_lower in title_lower or country_lower in snippet_lower)
                                    has_valid_skill = "snowflake" in title_lower or "snowflake" in snippet_lower
                                    
                                    if not (has_valid_location and has_valid_skill):
                                        continue
                                
                                # --------------------------------------------------------
                                # STAGE 3: DYNAMIC GEOGRAPHIC VALIDATION
                                # --------------------------------------------------------
                                if (location_lower not in snippet_lower and location_lower not in title_lower) and \
                                   (country_lower not in snippet_lower and country_lower not in title_lower):
                                    continue
                                
                                # --------------------------------------------------------
                                # STAGE 4: SKILL VALIDATION GUARD
                                # --------------------------------------------------------
                                if "snowflake" not in snippet_lower and "snowflake" not in title_lower:
                                    continue

                                # --------------------------------------------------------
                                # STAGE 5: CORPORATE EMPLOYMENT CLASSIFICATION
                                # --------------------------------------------------------
                                worked_status = "External Practitioner"
                                exclusion_words = ["at snowflake", "ex-snowflake", "formerly snowflake", "snowflake corp", "snowflake inc"]
                                if any(word in snippet_lower or word in title_lower for word in exclusion_words):
                                    worked_status = "Worked at Snowflake"
                                
                                if "experience:" in snippet_lower:
                                    experience_section = snippet_lower.split("experience:")[1]
                                    if "snowflake" in experience_section:
                                        worked_status = "Worked at Snowflake"
                                
                                # Deduping and adding records
                                if 'linkedin.com/in/' in url and url not in processed_urls:
                                    raw_title = r.get('title', 'Unknown Name')
                                    name = raw_title.split('-')[0].split('|')[0].strip()
                                    
                                    leads.append({
                                        'Name': name,
                                        'Country': country,
                                        'Target City': location,
                                        'LinkedIn URL': url,
                                        'Worked at Snowflake?': worked_status,
                                        'Snippet': snippet.strip()
                                    })
                                    processed_urls.add(url)
                                    unsaved_counter += 1
                                    new_links += 1
                                    
                                    if unsaved_counter >= SAVE_INTERVAL:
                                        save_to_excel(leads)
                                        unsaved_counter = 0
                            
                            if new_links > 0:
                                print(f"    [+] Added {new_links} strictly validated profiles for {country}.")
                            
                            time.sleep(random.uniform(3.5, 6.5))  
                                    
                    except Exception as search_error:
                        error_msg = str(search_error).lower()
                        print(f"    [!] Error encountered: {search_error}")
                        
                        if "time out" in error_msg or "timeout" in error_msg or "refused" in error_msg:
                            cooldown = random.uniform(120.0, 180.0)
                            print(f"    [~] Rate limit/timeout block. Cooling down for {int(cooldown)}s...")
                            time.sleep(cooldown)
                        else:
                            time.sleep(random.uniform(15.0, 30.0))
                        continue

            if unsaved_counter > 0:
                save_to_excel(leads)
                unsaved_counter = 0
                
        print(f"\n[+] Processing complete! Total verified records saved: {len(leads)}")

    except KeyboardInterrupt:
        print(("\n" + "="*50))
        print("[!] Execution halted by user. Emergency saving profiles...")
        save_to_excel(leads)
        print("="*50)
        sys.exit(0)

if __name__ == "__main__":
    search_snowflake_leads()
