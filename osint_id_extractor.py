#!/usr/bin/env python3
"""
Educational OSINT ID Extractor (Advanced Stealth Edition)
For legitimate security research and analysis purposes only
"""

import requests
import re
import time
import random
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import argparse
from fake_useragent import UserAgent
import cloudscraper
import warnings
warnings.filterwarnings('ignore')

class OSINTIDExtractor:
    def __init__(self, delay=2, jitter=1, use_tor=False):
        """
        Initialize the extractor with anti-blocking features
        
        Args:
            delay: Base delay between requests (legacy, overridden by mimic_human_behavior)
            jitter: Random jitter to add to delay (legacy)
            use_tor: Route through Tor network
        """
        self.delay = delay
        self.jitter = jitter
        self.ua = UserAgent()
        self.session = self._create_session(use_tor)
        self.found_ids = {
            'google_analytics': [],
            'google_adsense': [],
            'yandex_metrica': [],
            'exoclick': [],
            'trafficjunky': [],
            'juicyads': [],
            'eroadvertising': [],
            'plugrush': [],
            'matomo': [],
            'clicky': [],
            'histats': [],
            'other_tracking': []
        }
        
    def _setup_tor_session(self):
        """Advanced Tor session setup"""
        session = requests.Session()
        session.proxies = {
            'http': 'socks5h://127.0.0.1:9050',
            'https': 'socks5h://127.0.0.1:9050'
        }
        return session
        
    def _create_session(self, use_tor):
        """Create session with anti-blocking features"""
        if use_tor:
            session = self._setup_tor_session()
        else:
            session = requests.Session()
            
        # Randomize User-Agent
        session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
            
        return session
    
    def _mimic_human_behavior(self):
        """Simulate human-like browsing patterns"""
        # Random mouse movements timing
        time.sleep(random.uniform(0.5, 2.0))
        
        # Random scroll behavior
        time.sleep(random.uniform(0.3, 1.5))

    def _use_referer_spoofing(self, url):
        """Spoof referer header naturally"""
        referers = [
            'https://www.google.com/search?q=' + urlparse(url).netloc,
            'https://www.bing.com/search?q=' + urlparse(url).netloc,
            'https://duckduckgo.com/?q=' + urlparse(url).netloc,
            'https://t.co/',
            'https://www.facebook.com/'
        ]
        self.session.headers.update({
            'Referer': random.choice(referers)
        })

    def _bypass_cloudflare(self, url):
        """Advanced Cloudflare bypass"""
        try:
            scraper = cloudscraper.create_scraper(
                browser={
                    'browser': 'chrome',
                    'platform': 'linux',
                    'mobile': False
                }
            )
            response = scraper.get(url, timeout=30)
            return response.text
        except:
            return None
            
    def _rotate_headers(self):
        """Rotate headers to avoid fingerprinting"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept-Language': random.choice(['en-US,en;q=0.9', 'en-GB,en;q=0.8', 'en;q=0.7']),
            'Cache-Control': random.choice(['no-cache', 'max-age=0']),
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1'
        })
    
    def fetch_page(self, url, use_cloudscraper=False):
        """
        Fetch page with advanced anti-bot bypass
        
        Args:
            url: Target URL
            use_cloudscraper: Use Cloudflare bypass if needed
        """
        try:
            self._rotate_headers()
            self._use_referer_spoofing(url)
            self._mimic_human_behavior()
            
            if use_cloudscraper:
                return self._bypass_cloudflare(url)
            else:
                response = self.session.get(url, timeout=30, verify=False)
                response.raise_for_status()
                return response.text
            
        except requests.exceptions.RequestException as e:
            print(f"[-] Error fetching {url}: {e}")
            return None
    
    def extract_google_analytics(self, source):
        """Extract Google Analytics IDs (UA-XXXXXXXX-X, G-XXXXXXXX, AW-XXXXXXXX)"""
        patterns = [
            r'(?:UA|ua)-\d{4,10}-\d{1,4}',  # Universal Analytics
            r'G-[A-Z0-9]{10,12}',            # GA4
            r'(?:AW|aw)-\d{8,12}',           # Google Ads
            r'gtag\s*\(\s*[\'"]config[\'"]\s*,\s*[\'"]([A-Z0-9-]+)[\'"]',
            r'ga\s*\(\s*[\'"]create[\'"]\s*,\s*[\'"]([A-Z0-9-]+)[\'"]'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, source, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if match not in self.found_ids['google_analytics']:
                    self.found_ids['google_analytics'].append(match)
        
        # Google AdSense
        adsense_patterns = [
            r'ca-pub-\d{16}',
            r'pub-\d{16}',
            r'google_ad_client\s*=\s*[\'"]?(ca-pub-\d{16})[\'"]?',
            r'data-ad-client\s*=\s*[\'"]?(ca-pub-\d{16})[\'"]?'
        ]
        
        for pattern in adsense_patterns:
            matches = re.findall(pattern, source, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if match not in self.found_ids['google_adsense']:
                    self.found_ids['google_adsense'].append(match)
    
    def extract_yandex_metrica(self, source):
        """Extract Yandex Metrica IDs"""
        patterns = [
            r'ym\(\s*(\d{8,10})\s*,\s*[\'"]init[\'"]',
            r'yaCounter(\d{8,10})',
            r'metrika\.watch\s*\(\s*(\d{8,10})',
            r'metrika\.reachGoal\s*\(\s*(\d{8,10})'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, source, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if match not in self.found_ids['yandex_metrica']:
                    self.found_ids['yandex_metrica'].append(match)
    
    def extract_adult_ad_networks(self, source):
        """Extract adult advertising network IDs"""
        
        # ExoClick
        exo_patterns = [
            r'idsite\s*[:=]\s*(\d+)',
            r'idzone\s*[:=]\s*(\d+)',
            r'exoclick\.com.*?idsite=(\d+)',
            r'exo_.*?[\'"]?\s*id\s*[\'"]?\s*[:=]\s*[\'"]?(\d+)'
        ]
        
        # TrafficJunky
        tj_patterns = [
            r'trafficjunky\.com.*?pubid=(\d+)',
            r'trafficjunky\.com.*?affid=(\d+)',
            r'pub_id\s*[:=]\s*(\d+)',
            r'affiliate_id\s*[:=]\s*(\d+)'
        ]
        
        # JuicyAds
        ja_patterns = [
            r'juicyads\.com.*?pubid=(\d+)',
            r'juicyads\.com.*?siteid=(\d+)',
            r'jcap\s*[:=]\s*[\'"]?(\d+)'
        ]
        
        # EroAdvertising
        ea_patterns = [
            r'eroadvertising\.com.*?pubid=(\d+)',
            r'eroadvertising\.com.*?campid=(\d+)',
            r'ero_.*?id\s*[:=]\s*(\d+)'
        ]
        
        # PlugRush
        pr_patterns = [
            r'plugrush\.com.*?publisher=(\d+)',
            r'plugrush\.com.*?zone=(\d+)',
            r'pr_pub_id\s*[:=]\s*(\d+)',
            r'publisher_id\s*[:=]\s*(\d+)'
        ]
        
        patterns_map = {
            'exoclick': exo_patterns,
            'trafficjunky': tj_patterns,
            'juicyads': ja_patterns,
            'eroadvertising': ea_patterns,
            'plugrush': pr_patterns
        }
        
        for network, patterns in patterns_map.items():
            for pattern in patterns:
                matches = re.findall(pattern, source, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0]
                    if match and match not in self.found_ids[network]:
                        self.found_ids[network].append(match)
    
    def extract_analytics_platforms(self, source):
        """Extract other analytics platform IDs"""
        
        # Matomo (Piwik)
        matomo_patterns = [
            r'piwik\.trackPageView.*?idsite\s*[:=]\s*(\d+)',
            r'matomo\.trackPageView.*?idsite\s*[:=]\s*(\d+)',
            r'_paq\.push.*?setSiteId\s*\(\s*(\d+)\s*\)',
            r'siteId\s*:\s*(\d+)'
        ]
        
        # Clicky
        clicky_patterns = [
            r'clicky\.com.*?site=(\d+)',
            r'clicky_site_ids\s*=\s*(\d+)',
            r'site_id\s*:\s*(\d+)'
        ]
        
        # Histats
        histats_patterns = [
            r'histats\.com.*?site=(\d+)',
            r'hs_id\s*=\s*(\d+)',
            r'counter_custom.*?id\s*=\s*(\d+)'
        ]
        
        patterns_map = {
            'matomo': matomo_patterns,
            'clicky': clicky_patterns,
            'histats': histats_patterns
        }
        
        for platform, patterns in patterns_map.items():
            for pattern in patterns:
                matches = re.findall(pattern, source, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        match = match[0]
                    if match and match not in self.found_ids[platform]:
                        self.found_ids[platform].append(match)
    
    def extract_other_tracking_ids(self, source):
        """Extract miscellaneous tracking IDs"""
        patterns = [
            r'(?:pubid|affid|zoneid|siteid|campid|adid)\s*[:=]\s*[\'"]?(\d+[A-Za-z0-9_-]*)',
            r'tracking_id\s*[:=]\s*[\'"]?([A-Z0-9_-]+)',
            r'partner_id\s*[:=]\s*(\d+)',
            r'affiliate\s*[:=]\s*(\d+)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, source, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if match and match not in self.found_ids['other_tracking']:
                    self.found_ids['other_tracking'].append(match)
    
    def extract_scripts_urls(self, source, base_url):
        """Extract and analyze JavaScript URLs"""
        soup = BeautifulSoup(source, 'html.parser')
        script_urls = []
        
        for script in soup.find_all('script', src=True):
            script_url = urljoin(base_url, script['src'])
            script_urls.append(script_url)
        
        return script_urls
    
    def analyze_script(self, script_url):
        """Analyze external script for IDs"""
        script_content = self.fetch_page(script_url)
        if script_content:
            self.extract_all_ids(script_content)
    
    def extract_all_ids(self, source):
        """Run all ID extraction methods"""
        if not source:
            return
        
        self.extract_google_analytics(source)
        self.extract_yandex_metrica(source)
        self.extract_adult_ad_networks(source)
        self.extract_analytics_platforms(source)
        self.extract_other_tracking_ids(source)
    
    def crawl_page(self, url, depth=1, max_scripts=5):
        """
        Crawl a page and extract IDs
        
        Args:
            url: Target URL
            depth: Crawl depth (1 = main page only)
            max_scripts: Maximum external scripts to analyze
        """
        print(f"[*] Analyzing: {url}")
        
        # Fetch main page
        main_source = self.fetch_page(url)
        if not main_source:
            print("[-] Failed to fetch main page. Trying with advanced cloudscraper...")
            main_source = self.fetch_page(url, use_cloudscraper=True)
            
        if not main_source:
            return
        
        # Extract IDs from main page
        self.extract_all_ids(main_source)
        
        # Extract and analyze scripts
        script_urls = self.extract_scripts_urls(main_source, url)
        print(f"[*] Found {len(script_urls)} external scripts")
        
        # Analyze top scripts (limit to avoid detection)
        for script_url in script_urls[:max_scripts]:
            print(f"[*] Analyzing script: {script_url[:80]}...")
            self.analyze_script(script_url)
    
    def display_results(self):
        """Display extracted IDs in organized format"""
        print("\n" + "="*60)
        print("EXTRACTED TRACKING & ADVERTISING IDs")
        print("="*60)
        
        for category, ids in self.found_ids.items():
            if ids:
                unique_ids = list(set(ids))  # Remove duplicates
                print(f"\n[+] {category.upper().replace('_', ' ')} ({len(unique_ids)} found):")
                for id_val in unique_ids:
                    print(f"    • {id_val}")
        
        print("\n" + "="*60)
        print("[*] Analysis complete")
        print("="*60)
    
    def export_results(self, filename="osint_ids_found.txt"):
        """Export results to file"""
        with open(filename, 'w') as f:
            f.write("OSINT ID Extraction Results\n")
            f.write("="*50 + "\n\n")
            
            for category, ids in self.found_ids.items():
                if ids:
                    unique_ids = list(set(ids))
                    f.write(f"\n{category.upper().replace('_', ' ')}:\n")
                    for id_val in unique_ids:
                        f.write(f"  {id_val}\n")
        
        print(f"[*] Results exported to {filename}")

def main():
    parser = argparse.ArgumentParser(
        description="OSINT ID Extractor - Educational Tool for Security Research",
        epilog="For educational purposes only. Use responsibly and legally."
    )
    
    parser.add_argument('url', nargs='?', help='Target URL to analyze')
    parser.add_argument('-f', '--file', help='File containing URLs (one per line)')
    parser.add_argument('-t', '--tor', action='store_true', help='Route traffic through Tor')
    parser.add_argument('-e', '--export', help='Export results to file')
    parser.add_argument('-s', '--scripts', type=int, default=5, help='Max scripts to analyze (default: 5)')
    
    args = parser.parse_args()
    
    # Interactive mode if no URL provided
    if not args.url and not args.file:
        print("\n" + "="*60)
        print("OSINT ID EXTRACTOR - Advanced Educational Version")
        print("="*60)
        print("\n[!] For educational and legitimate security research only")
        print("[!] Ensure you have permission to analyze the target")
        print("\n" + "="*60)
        
        args.url = input("\nEnter target URL: ").strip()
        if not args.url:
            print("[-] No URL provided. Exiting.")
            return
    
    # Initialize extractor (Delay and Jitter arguments removed as they are handled by _mimic_human_behavior)
    extractor = OSINTIDExtractor(use_tor=args.tor)
    
    # Process single URL
    if args.url:
        if not args.url.startswith(('http://', 'https://')):
            args.url = 'https://' + args.url
        
        extractor.crawl_page(args.url, max_scripts=args.scripts)
        extractor.display_results()
        
        if args.export:
            extractor.export_results(args.export)
    
    # Process URL list
    elif args.file:
        with open(args.file, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        print(f"[*] Processing {len(urls)} URLs from {args.file}")
        
        for url in urls:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            extractor.crawl_page(url, max_scripts=args.scripts)
            print("\n" + "-"*40 + "\n")
        
        extractor.display_results()
        
        if args.export:
            extractor.export_results(args.export)

if __name__ == "__main__":
    main()
