

import os
import sys
import pandas as pd
from ddgs import DDGS
import time
import random

# Configuration
OUTPUT_FILE = "snowflake_15-july.xlsx"
SAVE_INTERVAL = 10  
MAX_RESULTS_PER_ITERATION = 100

# Your exact targeted countries
COUNTRIES = {
    
}

# Refined variations targeting actual snowflake skills
VARIATIONS = [
    "Data Engineer",
    "Snowflake Developer",
    "SQL Developer",
    "Database Engineer",
    "BI Developer",
    
    # Modern Data Stack & Transformation (Highly tied to Snowflake)
    "Analytics Engineer",
    "dbt Developer",
    "dbt Engineer",
    "ETL Engineer",
    "ELT Developer",
    "Data Pipeline Engineer",
    
    # Architecture & Infrastructure Management
    "Cloud Architect",
    "Data Warehouse Architect",
    "Cloud Data Engineer",
    "Data Infrastructure Engineer",
    "Database Administrator",
    "Data Warehouse Engineer",
    
    # Analytics & Science
    "Data Analyst",
    "BI Analyst",
    "Data Modeler",
    "Data Scientist",
    "Reporting Engineer",
    
    "Data Engineer", "Snowflake Developer", "SQL Developer", 
    "Database Engineer", "Analytics Engineer", "dbt Developer", 
    "Cloud Architect", "Data Warehouse Architect", "Data Analyst"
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
        columns_order = ['Name', 'Country', 'LinkedIn URL', 'Worked at Snowflake?', 'Snippet']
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
            for location in regions:
        # for country in COUNTRIES:
                for variation in VARIATIONS:
                
                    # Base search query structure
                    query = f'site:linkedin.com/in/ "{country}" "Snowflake" "{variation}"'
                    print(f"[*] Querying DDGS: Country=[{country.upper()}] | Skill=[{variation.upper()}]")
                    
                    try:
                        # Initializing freshly inside loop to handle network drops dynamically
                        with DDGS() as ddgs:
                            results = ddgs.text(query, max_results=MAX_RESULTS_PER_ITERATION)
                            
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
                                # STAGE 1: EXPLICIT COUNTRY VALIDATION GUARD
                                # --------------------------------------------------------
                                # This completely throws out wrong countries (like Pakistan or India) 
                                # that slip into search indexes via sidebar links.
                                country_lower = country.lower()
                                if country_lower not in snippet_lower and country_lower not in title_lower:
                                    continue
                                
                                # --------------------------------------------------------
                                # STAGE 2: SKILL VALIDATION GUARD
                                # --------------------------------------------------------
                                # This verifies that "snowflake" is an actual keyword on their preview text
                                if "snowflake" not in snippet_lower and "snowflake" not in title_lower:
                                    continue

                                # --------------------------------------------------------
                                # STAGE 3: CORPORATE EMPLOYMENT CLASSIFICATION
                                # --------------------------------------------------------
                                worked_status = "External Practitioner"
                                
                                # Broad footprint match
                                exclusion_words = ["at snowflake", "ex-snowflake", "formerly snowflake", "snowflake corp", "snowflake inc"]
                                if any(word in snippet_lower or word in title_lower for word in exclusion_words):
                                    worked_status = "Worked at Snowflake"
                                
                                # Structured experience block parsing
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
                                print(f"    [+] Added {new_links} strictly validated profiles from DDGS.")
                            
                            # Anti-throttling pacing delay
                            time.sleep(random.uniform(3.0, 6.0))  
                                    
                    except Exception as search_error:
                        print(f"    [!] DDGS connection issue or block encountered: {search_error}")
                        print(f"    [~] Taking a cool-down break to clear connection routes...")
                        time.sleep(random.uniform(15.0, 30.0))
                        continue

            if unsaved_counter > 0:
                save_to_excel(leads)
            print(f"\n[+] Processing complete. Verified records saved: {len(leads)}")

    except KeyboardInterrupt:
        print(("\n" + "="*50))
        print("[!] Execution halted by user. Emergency saving profiles...")
        save_to_excel(leads)
        print("="*50)
        sys.exit(0)

if __name__ == "__main__":
    search_snowflake_leads()