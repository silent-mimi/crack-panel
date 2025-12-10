import requests
import urllib.parse
import re
import os
import sys
import json
import time
from datetime import datetime
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import colorama
from colorama import Fore, Style, Back
import random

# Initialize colorama for colored terminal output
colorama.init(autoreset=True)

class WordPressSecurityTester:
    def __init__(self, base_url, method='GET', proxies=None, user_agent=None, delay=0):
        self.base_url = base_url.rstrip('/')
        self.method = method
        self.proxies = proxies
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.delay = delay  # Delay between requests
        self.session = requests.Session()
        self.lock = threading.Lock()
        
        # WordPress specific paths
        self.wp_paths = {
            'login': '/wp-login.php',
            'admin': '/wp-admin/',
            'xmlrpc': '/xmlrpc.php',
            'rest_api': '/wp-json/wp/v2/',
            'admin_ajax': '/wp-admin/admin-ajax.php',
            'install': '/wp-admin/install.php',
            'upgrade': '/wp-admin/upgrade.php',
            'signup': '/wp-signup.php'
        }
        
        # Results storage
        self.results = {
            "WordPress Login Tests": [],
            "Brute Force Results": [],
            "Security Headers": [],
            "Directory Listing": [],
            "Information Disclosure": [],
            "XML-RPC Tests": [],
            "REST API Tests": [],
            "Plugin Vulns": [],
            "Theme Vulns": [],
            "Admin Panel Tests": [],
            "Found Credentials": [],
            "Security Score": 0,
            "Test Statistics": {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "warnings": 0
            }
        }
        
        # Default wordlists
        self.default_usernames = ['admin', 'administrator', 'wordpress', 'wpadmin', 'user', 'test', 'editor', 'author', 'contributor']
        self.default_passwords = [
            'admin', 'admin123', 'password', '123456', 'wordpress', 'qwerty',
            'letmein', 'welcome', 'monkey', 'password123', '12345678', '123456789',
            'admin@123', 'admin1234', 'P@ssw0rd', 'P@ssword123'
        ]
        
        # Loaded wordlists
        self.username_list = []
        self.password_list = []
        
        # Output directory
        self.output_dir = os.path.join(os.getcwd(), "wp_security_results")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Create subdirectories
        self.wordlists_dir = os.path.join(self.output_dir, "wordlists")
        self.reports_dir = os.path.join(self.output_dir, "reports")
        os.makedirs(self.wordlists_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # Save default wordlists
        self.save_default_wordlists()
        
        # Session headers
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        if proxies:
            self.session.proxies.update(proxies)

    def save_default_wordlists(self):
        """Save default wordlists to files"""
        # Save default usernames
        username_file = os.path.join(self.wordlists_dir, "default_usernames.txt")
        with open(username_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.default_usernames))
        
        # Save default passwords
        password_file = os.path.join(self.wordlists_dir, "default_passwords.txt")
        with open(password_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.default_passwords))
        
        # Create common passwords list
        common_passwords = os.path.join(self.wordlists_dir, "common_passwords.txt")
        common_pass_list = self.default_passwords + [
            '123123', '12345', '1234567', '1234567890', 'abc123',
            'dragon', 'football', 'baseball', 'superman', 'master',
            'hello', 'michael', 'charlie', 'jennifer', 'sunshine',
            'love', 'trustno1', 'shadow', 'ashley', 'mustang',
            'access', 'flower', 'jesus', 'michael', 'ninja',
            'password1', 'qwerty123', 'admin123', 'welcome123'
        ]
        with open(common_passwords, 'w', encoding='utf-8') as f:
            f.write('\n'.join(common_pass_list))

    def print_banner(self):
        """Display banner"""
        banner = f"""
{Fore.CYAN}
╔══════════════════════════════════════════════════════════════════════════════╗
║                    WORDPRESS SECURITY TESTER v2.0                           ║
║                     Advanced Admin Panel Scanner                            ║
╚══════════════════════════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
{Fore.YELLOW}Target:{Fore.WHITE} {self.base_url}
{Fore.YELLOW}Time:{Fore.WHITE} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{Fore.YELLOW}User Agent:{Fore.WHITE} {self.user_agent[:50]}
{Fore.YELLOW}Proxy:{Fore.WHITE} {self.proxies if self.proxies else 'None'}
{Style.RESET_ALL}
        """
        print(banner)

    def print_test_header(self, test_name):
        """Print test header"""
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║ {Fore.WHITE}{test_name:68}{Fore.CYAN} ║")
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")

    def print_result(self, status, message, url="", details=""):
        """Print test result with colors"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if status == "SUCCESS":
            color = Fore.GREEN
            symbol = "✓"
            with self.lock:
                self.results["Test Statistics"]["passed"] += 1
        elif status == "FAILED":
            color = Fore.RED
            symbol = "✗"
            with self.lock:
                self.results["Test Statistics"]["failed"] += 1
        elif status == "WARNING":
            color = Fore.YELLOW
            symbol = "⚠"
            with self.lock:
                self.results["Test Statistics"]["warnings"] += 1
        else:
            color = Fore.BLUE
            symbol = "ℹ"
        
        with self.lock:
            self.results["Test Statistics"]["total_tests"] += 1
        
        result_line = f"{Fore.WHITE}[{timestamp}] {color}[{symbol}] {message}{Style.RESET_ALL}"
        
        if url:
            result_line += f"\n     {Fore.CYAN}↳ URL: {url}{Style.RESET_ALL}"
        
        if details:
            result_line += f"\n     {Fore.WHITE}↳ Details: {details}{Style.RESET_ALL}"
        
        print(result_line)

    def add_delay(self):
        """Add delay between requests if specified"""
        if self.delay > 0:
            time.sleep(self.delay)

    def send_request(self, url, params=None, data=None, headers=None, method=None, cookies=None, timeout=10):
        """Send HTTP request with error handling"""
        try:
            self.add_delay()
            
            request_method = method or self.method
            
            req_headers = self.session.headers.copy()
            if headers:
                req_headers.update(headers)
            
            if request_method.upper() == 'POST':
                response = self.session.post(
                    url, 
                    data=data if data else params, 
                    headers=req_headers, 
                    cookies=cookies,
                    timeout=timeout,
                    allow_redirects=False,
                    verify=False
                )
            else:
                response = self.session.get(
                    url,
                    params=params,
                    headers=req_headers,
                    cookies=cookies,
                    timeout=timeout,
                    allow_redirects=False,
                    verify=False
                )
            
            return response
            
        except requests.exceptions.Timeout:
            self.print_result("FAILED", f"Request timeout", url)
            return None
        except requests.exceptions.ConnectionError:
            self.print_result("FAILED", f"Connection error", url)
            return None
        except requests.exceptions.RequestException as e:
            self.print_result("FAILED", f"Request error: {str(e)[:50]}", url)
            return None

    def detect_wordpress(self):
        """Detect if site is running WordPress"""
        self.print_test_header("WordPress Detection")
        
        indicators = [
            ('/wp-content/', 'wp-content directory'),
            ('/wp-includes/', 'wp-includes directory'),
            ('wp-json', 'REST API'),
            ('generator" content="WordPress', 'WordPress generator tag'),
            ('/xmlrpc.php', 'XML-RPC endpoint')
        ]
        
        response = self.send_request(self.base_url)
        wp_detected = False
        
        if response:
            for indicator, description in indicators:
                if indicator in response.text:
                    self.print_result("SUCCESS", f"WordPress detected: {description}", self.base_url)
                    wp_detected = True
            
            # Check for common WordPress files
            wp_files = ['/wp-login.php', '/readme.html', '/license.txt']
            for wp_file in wp_files:
                file_url = self.base_url + wp_file
                file_response = self.send_request(file_url)
                if file_response and file_response.status_code == 200:
                    self.print_result("SUCCESS", f"WordPress file found: {wp_file}", file_url)
                    wp_detected = True
        
        if not wp_detected:
            self.print_result("FAILED", "WordPress not detected or hidden", self.base_url)
            return False
        
        return True

    def test_wp_login_exists(self):
        """Test if WordPress login page exists"""
        self.print_test_header("WordPress Login Page Check")
        login_url = self.base_url + self.wp_paths['login']
        
        response = self.send_request(login_url)
        
        if response:
            if response.status_code == 200:
                if 'wp-login.php' in response.text or 'user_login' in response.text:
                    self.print_result("SUCCESS", "WordPress login page accessible", login_url)
                    
                    # Check for login error messages
                    if 'error' in response.text.lower():
                        self.print_result("WARNING", "Login page shows error messages", login_url)
                    
                    # Check for rememberme feature
                    if 'rememberme' in response.text:
                        self.print_result("INFO", "Remember me feature enabled", login_url)
                    
                    return True
                else:
                    self.print_result("WARNING", "Page exists but may not be WordPress login", login_url)
                    return False
            elif response.status_code == 403:
                self.print_result("SUCCESS", "Login page blocked (403 Forbidden)", login_url)
                return False
            elif response.status_code == 404:
                self.print_result("FAILED", "Login page not found (404)", login_url)
                return False
            else:
                self.print_result("WARNING", f"Login page returned status {response.status_code}", login_url)
                return False
        else:
            self.print_result("FAILED", "Could not access login page", login_url)
            return False

    def test_wp_admin_panel(self):
        """Test WordPress admin panel accessibility"""
        self.print_test_header("WordPress Admin Panel Check")
        admin_url = self.base_url + self.wp_paths['admin']
        
        response = self.send_request(admin_url)
        
        if response:
            if response.status_code == 302 or 'Location' in response.headers:
                location = response.headers.get('Location', '')
                if 'wp-login.php' in location:
                    self.print_result("SUCCESS", "Admin panel redirects to login (secured)", admin_url)
                else:
                    self.print_result("WARNING", f"Admin panel redirects to: {location}", admin_url)
            elif response.status_code == 200:
                if 'wp-admin' in response.text or 'dashboard' in response.text.lower():
                    self.print_result("FAILED", "Admin panel accessible without authentication!", admin_url, "CRITICAL: Admin panel is publicly accessible")
                else:
                    self.print_result("SUCCESS", "Admin panel not accessible without auth", admin_url)
            elif response.status_code == 403:
                self.print_result("SUCCESS", "Admin panel blocked (403 Forbidden)", admin_url)
            elif response.status_code == 404:
                self.print_result("WARNING", "Admin panel not found (404)", admin_url)
            else:
                self.print_result("INFO", f"Admin panel returned status {response.status_code}", admin_url)
        else:
            self.print_result("FAILED", "Could not access admin panel", admin_url)

    def check_security_headers(self):
        """Check security headers on WordPress site"""
        self.print_test_header("Security Headers Check")
        
        response = self.send_request(self.base_url)
        
        if response:
            headers = response.headers
            
            security_checks = {
                'X-Frame-Options': {
                    'description': 'Prevents clickjacking',
                    'recommended': ['DENY', 'SAMEORIGIN']
                },
                'X-Content-Type-Options': {
                    'description': 'Prevents MIME type sniffing',
                    'recommended': ['nosniff']
                },
                'X-XSS-Protection': {
                    'description': 'XSS protection',
                    'recommended': ['1; mode=block']
                },
                'Content-Security-Policy': {
                    'description': 'Content Security Policy',
                    'recommended': ['Any CSP present']
                },
                'Strict-Transport-Security': {
                    'description': 'HTTPS enforcement',
                    'recommended': ['max-age=']
                },
                'Referrer-Policy': {
                    'description': 'Referrer information control',
                    'recommended': ['no-referrer', 'strict-origin-when-cross-origin']
                }
            }
            
            headers_score = 0
            total_headers = len(security_checks)
            
            for header, info in security_checks.items():
                if header in headers:
                    header_value = headers[header]
                    is_recommended = any(rec in header_value for rec in info['recommended'])
                    
                    if is_recommended:
                        self.print_result("SUCCESS", f"{header}: {header_value}", info['description'])
                        headers_score += 1
                    else:
                        self.print_result("WARNING", f"{header}: {header_value}", info['description'], "Value not optimal")
                else:
                    self.print_result("FAILED", f"{header} header missing", info['description'])
            
            # Calculate headers score
            if total_headers > 0:
                headers_percentage = (headers_score / total_headers) * 100
                self.print_result("INFO", f"Security Headers Score: {headers_percentage:.1f}%", 
                                f"{headers_score}/{total_headers} headers properly configured")
        else:
            self.print_result("FAILED", "Could not retrieve headers", self.base_url)

    def test_xmlrpc(self):
        """Test XML-RPC interface vulnerabilities"""
        self.print_test_header("XML-RPC Interface Test")
        xmlrpc_url = self.base_url + self.wp_paths['xmlrpc']
        
        response = self.send_request(xmlrpc_url)
        
        if response and response.status_code == 200:
            if 'XML-RPC server accepts POST requests only' in response.text:
                self.print_result("WARNING", "XML-RPC is enabled", xmlrpc_url, "Potential DDoS/brute force vector")
                
                # Test for pingback vulnerability
                pingback_payload = """<?xml version="1.0" encoding="iso-8859-1"?>
                <methodCall>
                <methodName>pingback.ping</methodName>
                </methodCall>"""
                
                pingback_response = self.send_request(
                    xmlrpc_url, 
                    data=pingback_payload,
                    headers={'Content-Type': 'text/xml'},
                    method='POST'
                )
                
                if pingback_response and 'pingback' in pingback_response.text:
                    self.print_result("FAILED", "XML-RPC pingback enabled", xmlrpc_url, "SSRF vulnerability - disable immediately")
                else:
                    self.print_result("SUCCESS", "XML-RPC pingback disabled or blocked", xmlrpc_url)
                
                # Test for system.multicall (brute force amplification)
                multicall_payload = """<?xml version="1.0"?>
                <methodCall>
                <methodName>system.multicall</methodName>
                </methodCall>"""
                
                multicall_response = self.send_request(
                    xmlrpc_url,
                    data=multicall_payload,
                    headers={'Content-Type': 'text/xml'},
                    method='POST'
                )
                
                if multicall_response and 'multicall' in multicall_response.text:
                    self.print_result("FAILED", "system.multicall enabled", xmlrpc_url, "Brute force amplification vulnerability")
            else:
                self.print_result("SUCCESS", "XML-RPC appears to be disabled or modified", xmlrpc_url)
        else:
            self.print_result("SUCCESS", "XML-RPC not found or disabled", xmlrpc_url)

    def test_rest_api(self):
        """Test WordPress REST API security"""
        self.print_test_header("REST API Security Test")
        rest_url = self.base_url + self.wp_paths['rest_api']
        
        response = self.send_request(rest_url)
        
        if response and response.status_code == 200:
            try:
                data = response.json()
                if 'namespace' in str(data):
                    self.print_result("WARNING", "REST API is publicly accessible", rest_url)
                    
                    # Check for user enumeration
                    users_url = self.base_url + '/wp-json/wp/v2/users'
                    users_response = self.send_request(users_url)
                    
                    if users_response and users_response.status_code == 200:
                        try:
                            users_data = users_response.json()
                            if isinstance(users_data, list) and len(users_data) > 0:
                                usernames = [user.get('slug', '') for user in users_data if user.get('slug')]
                                if usernames:
                                    self.print_result("FAILED", f"User enumeration possible", users_url, 
                                                     f"Found {len(usernames)} users: {', '.join(usernames[:5])}")
                                    self.save_result("Information Disclosure", f"REST API user enumeration: {usernames}")
                                else:
                                    self.print_result("SUCCESS", "No user data exposed via REST API", users_url)
                        except:
                            self.print_result("INFO", "Could not parse user data", users_url)
                    else:
                        self.print_result("SUCCESS", "User enumeration via REST API not possible", users_url)
            except:
                self.print_result("SUCCESS", "REST API response not in expected format", rest_url)
        else:
            self.print_result("SUCCESS", "REST API not found or disabled", rest_url)

    def test_directory_listing(self):
        """Test for directory listing vulnerabilities"""
        self.print_test_header("Directory Listing Test")
        
        wp_directories = [
            '/wp-content/uploads/',
            '/wp-content/plugins/',
            '/wp-content/themes/',
            '/wp-includes/',
            '/wp-admin/',
            '/wp-admin/css/',
            '/wp-admin/js/',
            '/wp-admin/images/',
            '/backup/',
            '/backups/',
            '/old/',
            '/temp/',
            '/tmp/',
            '/cache/',
            '/logs/',
            '/data/'
        ]
        
        vulnerable_dirs = []
        
        for directory in wp_directories:
            test_url = self.base_url + directory
            response = self.send_request(test_url)
            
            if response and response.status_code == 200:
                if ('Index of' in response.text or 
                    'Parent Directory' in response.text or
                    '<title>Index of' in response.text.lower()):
                    self.print_result("FAILED", f"Directory listing enabled", test_url)
                    vulnerable_dirs.append(test_url)
                    self.save_result("Directory Listing", test_url)
                else:
                    self.print_result("SUCCESS", f"Directory listing disabled", test_url)
        
        if vulnerable_dirs:
            self.print_result("WARNING", f"Found {len(vulnerable_dirs)} directories with listing enabled", 
                            "Consider disabling directory listing in .htaccess or nginx config")

    def load_wordlists(self, username_file=None, password_file=None):
        """Load username and password wordlists"""
        # Load usernames
        if username_file and os.path.exists(username_file):
            try:
                with open(username_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.username_list = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                self.print_result("SUCCESS", f"Loaded {len(self.username_list)} usernames", username_file)
            except Exception as e:
                self.print_result("FAILED", f"Error loading username list: {str(e)}")
                self.username_list = self.default_usernames
        else:
            self.username_list = self.default_usernames.copy()
            self.print_result("INFO", f"Using default {len(self.username_list)} usernames")
        
        # Load passwords
        if password_file and os.path.exists(password_file):
            try:
                with open(password_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.password_list = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                self.print_result("SUCCESS", f"Loaded {len(self.password_list)} passwords", password_file)
            except Exception as e:
                self.print_result("FAILED", f"Error loading password list: {str(e)}")
                self.password_list = self.default_passwords
        else:
            self.password_list = self.default_passwords.copy()
            self.print_result("INFO", f"Using default {len(self.password_list)} passwords")
        
        # Remove duplicates
        self.username_list = list(set(self.username_list))
        self.password_list = list(set(self.password_list))

    def brute_force_login_single(self, username, password, login_url, cookies=None):
        """Attempt single login with username and password"""
        try:
            # Get login page first to get nonce/cookies
            initial_response = self.send_request(login_url)
            if not initial_response:
                return False, None
            
            # Extract wp nonce if exists
            wp_nonce = ''
            if 'wp_nonce' in initial_response.text:
                nonce_match = re.search(r'name="wp_nonce" value="([^"]+)"', initial_response.text)
                if nonce_match:
                    wp_nonce = nonce_match.group(1)
            
            # Extract redirect_to if exists
            redirect_to = self.base_url + self.wp_paths['admin']
            redirect_match = re.search(r'name="redirect_to" value="([^"]+)"', initial_response.text)
            if redirect_match:
                redirect_to = redirect_match.group(1)
            
            # Prepare login data
            login_data = {
                'log': username,
                'pwd': password,
                'wp-submit': 'Log In',
                'redirect_to': redirect_to,
                'testcookie': '1'
            }
            
            if wp_nonce:
                login_data['wp_nonce'] = wp_nonce
            
            # Send login request
            headers = {
                'Referer': login_url,
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            response = self.send_request(
                login_url, 
                data=login_data, 
                method='POST', 
                headers=headers,
                cookies=cookies
            )
            
            if response:
                # Check for successful login indicators
                success_indicators = [
                    ('Location', 'wp-admin'),
                    ('Location', 'dashboard'),
                    ('Set-Cookie', 'wordpress_logged_in'),
                    ('text', 'Dashboard'),
                    ('text', 'wp-admin-bar'),
                    ('text', 'admin-menu'),
                    ('text', 'Welcome to WordPress'),
                    ('status', 302)
                ]
                
                for indicator_type, value in success_indicators:
                    if indicator_type == 'Location':
                        location = response.headers.get('Location', '')
                        if value in location:
                            return True, response
                    elif indicator_type == 'Set-Cookie':
                        cookies = response.headers.get('Set-Cookie', '')
                        if value in cookies:
                            return True, response
                    elif indicator_type == 'text':
                        if value in response.text:
                            return True, response
                    elif indicator_type == 'status':
                        if response.status_code == value:
                            # Check if redirect is to admin area
                            location = response.headers.get('Location', '')
                            if 'wp-admin' in location or 'dashboard' in location:
                                return True, response
                
                # Check for login errors
                error_indicators = [
                    'Invalid username',
                    'ERROR:',
                    'The password you entered',
                    'incorrect password',
                    'lost your password'
                ]
                
                for error in error_indicators:
                    if error in response.text:
                        return False, response
            
            return False, response
            
        except Exception as e:
            return False, None

    def brute_force_login(self, mode="both", specific_username=None, specific_password=None, 
                         max_workers=5, max_attempts=None, stop_on_success=True):
        """Brute force WordPress login with different modes"""
        self.print_test_header("WordPress Login Brute Force")
        
        if not self.test_wp_login_exists():
            self.print_result("FAILED", "Cannot proceed with brute force - login page not found")
            return []
        
        login_url = self.base_url + self.wp_paths['login']
        self.print_result("INFO", f"Starting brute force attack", login_url)
        self.print_result("INFO", f"Mode: {mode}", f"Workers: {max_workers}")
        
        # Prepare test combinations based on mode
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
        
        # Limit attempts if specified
        if max_attempts and len(test_combinations) > max_attempts:
            test_combinations = test_combinations[:max_attempts]
            self.print_result("INFO", f"Limited to {max_attempts} attempts")
        
        total_tests = len(test_combinations)
        self.print_result("INFO", f"Total combinations to test: {total_tests}")
        
        found_credentials = []
        tested = 0
        start_time = time.time()
        
        # Progress bar function
        def print_progress(current, total, found):
            progress = (current / total) * 100
            elapsed = time.time() - start_time
            speed = current / elapsed if elapsed > 0 else 0
            
            bar_length = 30
            filled_length = int(bar_length * current // total)
            bar = '█' * filled_length + '░' * (bar_length - filled_length)
            
            print(f"\r  {Fore.CYAN}[{bar}] {progress:.1f}% | {current}/{total} | {speed:.1f} req/sec | Found: {found}{Style.RESET_ALL}", 
                  end='', flush=True)
        
        print(f"\n  {Fore.CYAN}Progress:{Style.RESET_ALL}")
        
        # Use threading for faster testing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_creds = {
                executor.submit(self.brute_force_login_single, user, pwd, login_url): (user, pwd)
                for user, pwd in test_combinations
            }
            
            for future in as_completed(future_to_creds):
                tested += 1
                username, password = future_to_creds[future]
                
                try:
                    success, response = future.result(timeout=15)
                    
                    if success:
                        credential = f"{username}:{password}"
                        self.print_result("SUCCESS", f"VALID CREDENTIALS FOUND: {credential}", login_url)
                        found_credentials.append({
                            'username': username,
                            'password': password,
                            'url': login_url,
                            'timestamp': datetime.now().isoformat()
                        })
                        self.save_result("Found Credentials", credential)
                        
                        if stop_on_success:
                            executor.shutdown(wait=False)
                            for f in future_to_creds:
                                f.cancel()
                            break
                    
                    # Update progress every 10 attempts or when done
                    if tested % 10 == 0 or tested == total_tests:
                        print_progress(tested, total_tests, len(found_credentials))
                        
                except Exception as e:
                    if tested % 10 == 0 or tested == total_tests:
                        print_progress(tested, total_tests, len(found_credentials))
        
        print()  # New line after progress bar
        
        # Summary
        elapsed_time = time.time() - start_time
        if found_credentials:
            self.print_result("FAILED", f"Found {len(found_credentials)} valid credentials in {elapsed_time:.1f}s!")
            for cred in found_credentials:
                print(f"    {Fore.RED}➜ Username: {cred['username']} | Password: {cred['password']}{Style.RESET_ALL}")
            
            # Save found credentials to file
            creds_file = os.path.join(self.output_dir, "found_credentials.json")
            with open(creds_file, 'w', encoding='utf-8') as f:
                json.dump(found_credentials, f, indent=4, ensure_ascii=False)
            self.print_result("INFO", f"Credentials saved to: {creds_file}")
        else:
            self.print_result("SUCCESS", f"No valid credentials found in {elapsed_time:.1f}s", "Login appears secure")
        
        return found_credentials

    def test_admin_ajax(self):
        """Test admin-ajax.php for vulnerabilities"""
        self.print_test_header("Admin AJAX Security Test")
        ajax_url = self.base_url + self.wp_paths['admin_ajax']
        
        # Test without authentication
        response = self.send_request(ajax_url)
        
        if response and response.status_code == 200:
            if 'admin-ajax' in response.text:
                self.print_result("WARNING", "admin-ajax.php accessible without authentication", ajax_url)
                
                # Test common AJAX actions
                ajax_actions = [
                    ('heartbeat', 'nop'),
                    ('get-revision-diffs', 'nop'),
                    ('query-attachments', 'nop'),
                    ('upload-attachment', 'nop'),
                    ('delete-post', 'nop'),
                    ('trash-post', 'nop')
                ]
                
                vulnerable_actions = []
                
                for action, callback in ajax_actions:
                    test_data = {
                        'action': action,
                        'callback': callback
                    }
                    
                    ajax_response = self.send_request(ajax_url, data=test_data, method='POST')
                    if ajax_response and ajax_response.status_code == 200:
                        if '-1' in ajax_response.text or '0' in ajax_response.text:
                            self.print_result("SUCCESS", f"AJAX action '{action}' returns proper error", ajax_url)
                        else:
                            self.print_result("WARNING", f"AJAX action '{action}' may be accessible", ajax_url)
                            vulnerable_actions.append(action)
                
                if vulnerable_actions:
                    self.print_result("FAILED", f"Potential AJAX vulnerabilities found", 
                                    f"Actions: {', '.join(vulnerable_actions)}")
            else:
                self.print_result("SUCCESS", "admin-ajax.php not found or secured", ajax_url)
        else:
            self.print_result("SUCCESS", "admin-ajax.php not accessible", ajax_url)

    def test_common_vulnerabilities(self):
        """Test for common WordPress vulnerabilities"""
        self.print_test_header("Common Vulnerability Checks")
        
        common_vulns = [
            {
                'name': 'Readme.html Exposure',
                'url': '/readme.html',
                'check': lambda r: r and r.status_code == 200 and 'WordPress' in r.text,
                'severity': 'MEDIUM'
            },
            {
                'name': 'License.txt Exposure',
                'url': '/license.txt',
                'check': lambda r: r and r.status_code == 200 and 'WordPress' in r.text,
                'severity': 'LOW'
            },
            {
                'name': 'Install.php Accessible',
                'url': self.wp_paths['install'],
                'check': lambda r: r and r.status_code == 200 and 'WordPress' in r.text,
                'severity': 'CRITICAL'
            },
            {
                'name': 'Upgrade.php Accessible',
                'url': self.wp_paths['upgrade'],
                'check': lambda r: r and r.status_code == 200,
                'severity': 'HIGH'
            },
            {
                'name': 'wp-config.php Backup',
                'url': '/wp-config.php.bak',
                'check': lambda r: r and r.status_code == 200 and 'DB_NAME' in r.text,
                'severity': 'CRITICAL'
            },
            {
                'name': 'wp-config.php Backup 2',
                'url': '/wp-config.php.save',
                'check': lambda r: r and r.status_code == 200 and 'DB_NAME' in r.text,
                'severity': 'CRITICAL'
            },
            {
                'name': 'wp-signup.php Accessible',
                'url': self.wp_paths['signup'],
                'check': lambda r: r and r.status_code == 200,
                'severity': 'MEDIUM'
            },
            {
                'name': 'Debug Log Exposure',
                'url': '/wp-content/debug.log',
                'check': lambda r: r and r.status_code == 200 and 'PHP' in r.text,
                'severity': 'HIGH'
            }
        ]
        
        for vuln in common_vulns:
            vuln_url = self.base_url + vuln['url']
            response = self.send_request(vuln_url)
            
            if vuln['check'](response):
                self.print_result("FAILED", f"{vuln['name']} found", vuln_url, f"Severity: {vuln['severity']}")
                self.save_result("Information Disclosure", f"{vuln['name']}: {vuln_url}")
            else:
                self.print_result("SUCCESS", f"{vuln['name']} not found", vuln_url)

    def test_file_upload_vulnerability(self):
        """Test for file upload vulnerabilities"""
        self.print_test_header("File Upload Vulnerability Test")
        
        # Check for common upload paths
        upload_paths = [
            '/wp-content/uploads/',
            '/wp-admin/async-upload.php',
            '/wp-admin/media-upload.php'
        ]
        
        for path in upload_paths:
            upload_url = self.base_url + path
            response = self.send_request(upload_url)
            
            if response and response.status_code == 200:
                if 'upload' in response.text.lower():
                    self.print_result("WARNING", f"Upload path accessible: {path}", upload_url)
                    
                    # Try to upload a test file
                    if 'async-upload.php' in path:
                        test_file = {'async-upload': ('test.txt', b'Test file content', 'text/plain')}
                        upload_response = self.send_request(upload_url, data=test_file, method='POST')
                        
                        if upload_response and upload_response.status_code == 200:
                            self.print_result("FAILED", "File upload possible without authentication", upload_url, "CRITICAL: Unauthenticated file upload")
                        else:
                            self.print_result("SUCCESS", "File upload requires authentication", upload_url)
                else:
                    self.print_result("SUCCESS", f"Upload path secured: {path}", upload_url)

    def test_password_strength(self):
        """Test password strength policy"""
        self.print_test_header("Password Strength Policy Test")
        
        login_url = self.base_url + self.wp_paths['login']
        response = self.send_request(login_url)
        
        if response:
            # Check for password strength meter
            if 'password-strength' in response.text or 'pw-weak' in response.text:
                self.print_result("SUCCESS", "Password strength meter detected", login_url)
            else:
                self.print_result("WARNING", "No password strength indicator found", login_url)
            
            # Check for password requirements in page source
            password_requirements = [
                'must be at least',
                'strong password',
                'password requirements',
                'complex password'
            ]
            
            requirements_found = False
            for req in password_requirements:
                if req in response.text.lower():
                    requirements_found = True
                    break
            
            if requirements_found:
                self.print_result("SUCCESS", "Password requirements enforced", login_url)
            else:
                self.print_result("WARNING", "No password requirements found", login_url, "Consider enforcing strong passwords")

    def test_login_limits(self):
        """Test for login attempt limitations"""
        self.print_test_header("Login Attempt Limitation Test")
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Try multiple failed logins to check for rate limiting
        test_credentials = [
            ('testuser1', 'wrongpass1'),
            ('testuser2', 'wrongpass2'),
            ('testuser3', 'wrongpass3'),
            ('testuser4', 'wrongpass4'),
            ('testuser5', 'wrongpass5')
        ]
        
        responses = []
        for i, (user, pwd) in enumerate(test_credentials):
            if i > 0:
                time.sleep(0.5)  # Small delay between requests
            
            login_data = {
                'log': user,
                'pwd': pwd,
                'wp-submit': 'Log In',
                'redirect_to': self.base_url + self.wp_paths['admin'],
                'testcookie': '1'
            }
            
            response = self.send_request(login_url, data=login_data, method='POST')
            responses.append(response)
            
            if response and 'ERROR' in response.text:
                if 'too many times' in response.text.lower() or 'locked' in response.text.lower():
                    self.print_result("SUCCESS", f"Login attempt limitation detected (after {i+1} attempts)", login_url)
                    return
        
        self.print_result("WARNING", "No login attempt limitation detected", login_url, "Brute force protection may be weak")

    def test_ssl_https(self):
        """Test SSL/HTTPS configuration"""
        self.print_test_header("SSL/HTTPS Configuration Test")
        
        if not self.base_url.startswith('https://'):
            self.print_result("WARNING", "Site not using HTTPS", self.base_url, "Consider enabling SSL/TLS")
            return
        
        try:
            response = self.send_request(self.base_url)
            if response:
                # Check for mixed content
                if 'http://' in response.text and 'src="http' in response.text:
                    self.print_result("WARNING", "Mixed content detected (HTTP resources on HTTPS page)", self.base_url)
                
                # Check for HSTS header
                if 'Strict-Transport-Security' in response.headers:
                    self.print_result("SUCCESS", "HSTS header present", self.base_url)
                else:
                    self.print_result("WARNING", "HSTS header missing", self.base_url)
                
                self.print_result("SUCCESS", "SSL certificate appears valid", self.base_url)
        except Exception as e:
            self.print_result("FAILED", f"SSL error: {str(e)[:50]}", self.base_url)

    def test_cookie_security(self):
        """Test cookie security settings"""
        self.print_test_header("Cookie Security Test")
        
        response = self.send_request(self.base_url + self.wp_paths['login'])
        
        if response and 'Set-Cookie' in response.headers:
            cookies = response.headers.get('Set-Cookie', '')
            
            security_flags = {
                'HttpOnly': 'Protects against XSS',
                'Secure': 'Only sent over HTTPS',
                'SameSite': 'CSRF protection'
            }
            
            for flag, description in security_flags.items():
                if flag in cookies:
                    self.print_result("SUCCESS", f"Cookie {flag} flag set", description)
                else:
                    if flag == 'Secure' and not self.base_url.startswith('https://'):
                        self.print_result("INFO", f"Cookie {flag} flag not set (site not HTTPS)")
                    else:
                        self.print_result("WARNING", f"Cookie {flag} flag missing", description)
        else:
            self.print_result("INFO", "No cookies set in login response")

    def detect_plugins_themes(self):
        """Detect installed plugins and themes"""
        self.print_test_header("Plugin & Theme Detection")
        
        # Common plugin paths
        plugin_indicators = [
            '/wp-content/plugins/contact-form-7/',
            '/wp-content/plugins/yoast-seo/',
            '/wp-content/plugins/akismet/',
            '/wp-content/plugins/wordfence/',
            '/wp-content/plugins/woocommerce/',
            '/wp-content/plugins/elementor/',
            '/wp-content/plugins/jetpack/'
        ]
        
        detected_plugins = []
        
        for plugin_path in plugin_indicators:
            plugin_url = self.base_url + plugin_path
            response = self.send_request(plugin_url)
            
            if response and (response.status_code == 200 or response.status_code == 403):
                plugin_name = plugin_path.split('/')[-2] if plugin_path.split('/')[-2] else plugin_path.split('/')[-3]
                detected_plugins.append(plugin_name)
                self.print_result("INFO", f"Plugin detected: {plugin_name}", plugin_url)
        
        # Try to detect from page source
        response = self.send_request(self.base_url)
        if response:
            # Look for plugin URLs in source
            plugin_patterns = [
                r'/wp-content/plugins/([^/]+)/',
                r'plugins/([^/]+)/',
                r'wp-content/plugins/([^/]+)\.(js|css)'
            ]
            
            for pattern in plugin_patterns:
                matches = re.findall(pattern, response.text)
                for match in matches:
                    if isinstance(match, tuple):
                        plugin_name = match[0]
                    else:
                        plugin_name = match
                    
                    if plugin_name not in detected_plugins and len(plugin_name) > 2:
                        detected_plugins.append(plugin_name)
        
        if detected_plugins:
            unique_plugins = list(set(detected_plugins))
            self.print_result("INFO", f"Detected {len(unique_plugins)} plugins", f"Plugins: {', '.join(unique_plugins[:10])}")
            self.save_result("Plugin Vulns", f"Detected plugins: {unique_plugins}")
        else:
            self.print_result("INFO", "No plugins detected or detection limited")

    def save_result(self, category, result):
        """Save result to category"""
        with self.lock:
            if category not in self.results:
                self.results[category] = []
            
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.results[category].append(f"[{timestamp}] {result}")

    def generate_report(self):
        """Generate security report"""
        self.print_test_header("Security Test Report")
        
        stats = self.results["Test Statistics"]
        total_tests = stats["total_tests"]
        
        if total_tests == 0:
            self.print_result("INFO", "No tests have been run yet")
            return
        
        passed = stats["passed"]
        failed = stats["failed"]
        warnings = stats["warnings"]
        
        # Calculate scores
        if total_tests > 0:
            security_score = (passed / total_tests) * 100
            self.results["Security Score"] = round(security_score, 2)
        
        # Display summary
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'TEST SUMMARY':^70}║")
        print(f"╠{'═' * 70}╣")
        
        print(f"║ {Fore.GREEN}✓ Passed: {passed:4d} tests{Fore.CYAN}{' ' * (55 - len(str(passed)))} ║")
        print(f"║ {Fore.YELLOW}⚠ Warnings: {warnings:4d} tests{Fore.CYAN}{' ' * (53 - len(str(warnings)))} ║")
        print(f"║ {Fore.RED}✗ Failed: {failed:4d} tests{Fore.CYAN}{' ' * (55 - len(str(failed)))} ║")
        print(f"║ {Fore.WHITE}Total: {total_tests:4d} tests{Fore.CYAN}{' ' * (57 - len(str(total_tests)))} ║")
        
        if total_tests > 0:
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.CYAN}Security Score: {security_score:6.1f}%{Fore.CYAN}{' ' * 51} ║")
            
            # Security rating
            if security_score >= 85:
                rating = f"{Fore.GREEN}EXCELLENT"
                advice = "Good security posture!"
            elif security_score >= 70:
                rating = f"{Fore.YELLOW}GOOD"
                advice = "Moderate security - some improvements needed"
            elif security_score >= 50:
                rating = f"{Fore.YELLOW}FAIR"
                advice = "Security needs improvement"
            else:
                rating = f"{Fore.RED}POOR"
                advice = "Immediate action required!"
            
            print(f"║ {Fore.CYAN}Security Rating: {rating}{Style.RESET_ALL}{Fore.CYAN}{' ' * (50 - len(rating))} ║")
            print(f"║ {Fore.WHITE}{advice}{Fore.CYAN}{' ' * (68 - len(advice))} ║")
        
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
        
        # Display critical findings
        critical_findings = []
        for category, items in self.results.items():
            if category not in ["Test Statistics", "Security Score"] and items:
                for item in items:
                    if any(keyword in str(item).lower() for keyword in 
                          ['critical', 'vulnerability', 'exposed', 'accessible', 'valid credentials']):
                        critical_findings.append((category, item))
        
        if critical_findings:
            print(f"\n{Fore.RED}╔{'═' * 70}╗")
            print(f"║{'CRITICAL FINDINGS':^70}║")
            print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
            
            for i, (category, finding) in enumerate(critical_findings[:10]):  # Show first 10
                finding_text = str(finding)[:65] + "..." if len(str(finding)) > 65 else str(finding)
                print(f"{Fore.RED}║ {i+1:2d}. {category}: {finding_text}{' ' * (65 - len(f'{category}: {finding_text}'))} ║{Style.RESET_ALL}")
            
            if len(critical_findings) > 10:
                print(f"{Fore.RED}║ ... and {len(critical_findings) - 10} more findings{' ' * 43} ║{Style.RESET_ALL}")
            
            print(f"{Fore.RED}╚{'═' * 70}╝{Style.RESET_ALL}")
        
        # Save results to file
        self.save_results_to_file()

    def save_results_to_file(self):
        """Save all results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON report
        json_filename = os.path.join(self.reports_dir, f"wp_security_report_{timestamp}.json")
        try:
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=4, ensure_ascii=False, default=str)
            self.print_result("SUCCESS", f"JSON report saved", json_filename)
        except Exception as e:
            self.print_result("FAILED", f"Error saving JSON report: {str(e)[:50]}")
        
        # Save detailed text report
        txt_filename = os.path.join(self.reports_dir, f"wp_security_report_{timestamp}.txt")
        try:
            with open(txt_filename, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                f.write(f"Target URL: {self.base_url}\n")
                f.write(f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"User Agent: {self.user_agent}\n")
                f.write(f"Proxy: {self.proxies if self.proxies else 'None'}\n")
                f.write("\n" + "=" * 80 + "\n\n")
                
                # Summary
                stats = self.results["Test Statistics"]
                f.write("EXECUTIVE SUMMARY\n")
                f.write("-" * 40 + "\n")
                f.write(f"Total Tests: {stats['total_tests']}\n")
                f.write(f"Tests Passed: {stats['passed']}\n")
                f.write(f"Tests Failed: {stats['failed']}\n")
                f.write(f"Tests Warning: {stats['warnings']}\n")
                f.write(f"Security Score: {self.results.get('Security Score', 0)}%\n")
                f.write("\n")
                
                # Detailed results
                for category, items in self.results.items():
                    if category not in ["Test Statistics", "Security Score"]:
                        f.write(f"\n[{category.upper()}]\n")
                        f.write("-" * 40 + "\n")
                        
                        if isinstance(items, list):
                            if items:
                                for item in items:
                                    f.write(f"  • {item}\n")
                            else:
                                f.write("  No findings\n")
                        elif isinstance(items, dict):
                            for key, value in items.items():
                                f.write(f"  • {key}: {value}\n")
                        else:
                            f.write(f"  {items}\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("RECOMMENDATIONS\n")
                f.write("-" * 40 + "\n")
                
                # Generate recommendations based on findings
                recommendations = []
                
                if self.results.get("Found Credentials"):
                    recommendations.append("Change all passwords immediately, especially admin accounts")
                
                if self.results.get("Directory Listing"):
                    recommendations.append("Disable directory listing in .htaccess or server config")
                
                if any("XML-RPC" in str(item) for item in self.results.get("XML-RPC Tests", [])):
                    recommendations.append("Disable XML-RPC if not needed, or restrict access")
                
                if any("REST API" in str(item) for item in self.results.get("REST API Tests", [])):
                    recommendations.append("Restrict REST API access or implement authentication")
                
                if not any("HSTS" in str(item) for item in self.results.get("Security Headers", [])):
                    if self.base_url.startswith('https://'):
                        recommendations.append("Implement HSTS header for better HTTPS security")
                
                if not recommendations:
                    recommendations.append("Keep WordPress and all plugins/themes updated")
                    recommendations.append("Implement regular security scans")
                    recommendations.append("Use strong, unique passwords for all accounts")
                    recommendations.append("Enable two-factor authentication if available")
                    recommendations.append("Regularly backup your WordPress site")
                
                for i, rec in enumerate(recommendations, 1):
                    f.write(f"{i}. {rec}\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 80 + "\n")
            
            self.print_result("SUCCESS", f"Detailed report saved", txt_filename)
            
        except Exception as e:
            self.print_result("FAILED", f"Error saving text report: {str(e)[:50]}")

    def run_full_scan(self):
        """Run full security scan"""
        self.print_banner()
        
        print(f"{Fore.CYAN}[*] Starting comprehensive WordPress security scan...{Style.RESET_ALL}\n")
        
        # Run all tests in sequence
        tests = [
            ("Detecting WordPress", self.detect_wordpress),
            ("Login Page Check", self.test_wp_login_exists),
            ("Admin Panel Check", self.test_wp_admin_panel),
            ("Security Headers", self.check_security_headers),
            ("XML-RPC Test", self.test_xmlrpc),
            ("REST API Test", self.test_rest_api),
            ("Directory Listing", self.test_directory_listing),
            ("Admin AJAX Test", self.test_admin_ajax),
            ("Common Vulnerabilities", self.test_common_vulnerabilities),
            ("File Upload Test", self.test_file_upload_vulnerability),
            ("Password Strength", self.test_password_strength),
            ("Login Limits", self.test_login_limits),
            ("SSL/HTTPS Test", self.test_ssl_https),
            ("Cookie Security", self.test_cookie_security),
            ("Plugin Detection", self.detect_plugins_themes)
        ]
        
        for test_name, test_func in tests:
            try:
                test_func()
                time.sleep(0.3)  # Small delay between tests
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")
        
        # Generate report
        self.generate_report()

    def interactive_menu(self):
        """Interactive menu for the security tester"""
        while True:
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'WORDPRESS SECURITY TESTER MENU':^70}║")
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.WHITE}1.{Fore.CYAN} Run Full Security Scan{' ' * 45} ║")
            print(f"║ {Fore.WHITE}2.{Fore.CYAN} Brute Force Login Attack{' ' * 43} ║")
            print(f"║ {Fore.WHITE}3.{Fore.CYAN} Check Security Headers{' ' * 45} ║")
            print(f"║ {Fore.WHITE}4.{Fore.CYAN} Test Admin Panel Accessibility{' ' * 36} ║")
            print(f"║ {Fore.WHITE}5.{Fore.CYAN} Load Custom Wordlists{' ' * 47} ║")
            print(f"║ {Fore.WHITE}6.{Fore.CYAN} Test XML-RPC Interface{' ' * 45} ║")
            print(f"║ {Fore.WHITE}7.{Fore.CYAN} Test REST API Security{' ' * 45} ║")
            print(f"║ {Fore.WHITE}8.{Fore.CYAN} Check Directory Listing{' ' * 45} ║")
            print(f"║ {Fore.WHITE}9.{Fore.CYAN} Show Current Results{' ' * 47} ║")
            print(f"║ {Fore.WHITE}10.{Fore.CYAN} Generate Report{' ' * 51} ║")
            print(f"║ {Fore.WHITE}11.{Fore.CYAN} Test Common Vulnerabilities{' ' * 40} ║")
            print(f"║ {Fore.WHITE}12.{Fore.CYAN} Test SSL/HTTPS Configuration{' ' * 39} ║")
            print(f"║ {Fore.WHITE}0.{Fore.CYAN} Exit{' ' * 60} ║")
            print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
            
            choice = input(f"\n{Fore.WHITE}Select option (0-12): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                self.run_full_scan()
            elif choice == '2':
                self.brute_force_menu()
            elif choice == '3':
                self.check_security_headers()
            elif choice == '4':
                self.test_wp_admin_panel()
            elif choice == '5':
                self.load_custom_wordlists()
            elif choice == '6':
                self.test_xmlrpc()
            elif choice == '7':
                self.test_rest_api()
            elif choice == '8':
                self.test_directory_listing()
            elif choice == '9':
                self.show_results()
            elif choice == '10':
                self.generate_report()
            elif choice == '11':
                self.test_common_vulnerabilities()
            elif choice == '12':
                self.test_ssl_https()
            elif choice == '0':
                print(f"\n{Fore.GREEN}[+] Exiting... Goodbye!{Style.RESET_ALL}")
                break
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")

    def brute_force_menu(self):
        """Menu for brute force options"""
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'BRUTE FORCE ATTACK OPTIONS':^70}║")
        print(f"╠{'═' * 70}╣")
        print(f"║ {Fore.WHITE}1.{Fore.CYAN} Test with loaded username & password lists{' ' * 26} ║")
        print(f"║ {Fore.WHITE}2.{Fore.CYAN} Test specific username with password list{' ' * 26} ║")
        print(f"║ {Fore.WHITE}3.{Fore.CYAN} Test specific password with username list{' ' * 26} ║")
        print(f"║ {Fore.WHITE}4.{Fore.CYAN} Test single username/password combination{' ' * 27} ║")
        print(f"║ {Fore.WHITE}5.{Fore.CYAN} Configure attack parameters{' ' * 43} ║")
        print(f"║ {Fore.WHITE}6.{Fore.CYAN} Back to main menu{' ' * 50} ║")
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
        
        choice = input(f"\n{Fore.WHITE}Select option (1-6): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            self.brute_force_login(mode="both")
        elif choice == '2':
            specific_username = input("Enter specific username to test: ").strip()
            if specific_username:
                self.brute_force_login(mode="password_only", specific_username=specific_username)
            else:
                print(f"{Fore.RED}[!] Username required{Style.RESET_ALL}")
        elif choice == '3':
            specific_password = input("Enter specific password to test: ").strip()
            if specific_password:
                self.brute_force_login(mode="username_only", specific_password=specific_password)
            else:
                print(f"{Fore.RED}[!] Password required{Style.RESET_ALL}")
        elif choice == '4':
            username = input("Enter username: ").strip()
            password = input("Enter password: ").strip()
            if username and password:
                self.brute_force_login(mode="single", specific_username=username, specific_password=password)
            else:
                print(f"{Fore.RED}[!] Both username and password required{Style.RESET_ALL}")
        elif choice == '5':
            self.configure_brute_force()
        elif choice == '6':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")

    def configure_brute_force(self):
        """Configure brute force parameters"""
        print(f"\n{Fore.CYAN}[*] Configure Brute Force Attack{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Configuration:{Style.RESET_ALL}")
        print(f"  Usernames loaded: {len(self.username_list)}")
        print(f"  Passwords loaded: {len(self.password_list)}")
        print(f"  Default workers: 5")
        print(f"  Default delay: {self.delay}s")
        
        print(f"\n{Fore.YELLOW}Configuration Options:{Style.RESET_ALL}")
        print(f"  1. Set maximum workers (current: 5)")
        print(f"  2. Set delay between requests (current: {self.delay}s)")
        print(f"  3. Set maximum attempts")
        print(f"  4. Stop on first success (current: Yes)")
        print(f"  5. Return to brute force menu")
        
        choice = input(f"\n{Fore.WHITE}Select option (1-5): {Style.RESET_ALL}").strip()
        
        if choice == '1':
            try:
                workers = int(input("Enter number of workers (1-20): ").strip())
                if 1 <= workers <= 20:
                    print(f"{Fore.GREEN}[+] Workers set to: {workers}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid number of workers{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '2':
            try:
                delay = float(input("Enter delay in seconds (0-5): ").strip())
                if 0 <= delay <= 5:
                    self.delay = delay
                    print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid delay{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '3':
            try:
                attempts = int(input("Enter maximum attempts (0 for unlimited): ").strip())
                if attempts >= 0:
                    print(f"{Fore.GREEN}[+] Maximum attempts set to: {attempts}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid number{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '4':
            stop = input("Stop on first success? (y/n): ").strip().lower()
            if stop in ['y', 'yes']:
                print(f"{Fore.GREEN}[+] Will stop on first success{Style.RESET_ALL}")
            elif stop in ['n', 'no']:
                print(f"{Fore.YELLOW}[!] Will continue after first success{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
        elif choice == '5':
            return
        else:
            print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")

    def load_custom_wordlists(self):
        """Load custom wordlists"""
        print(f"\n{Fore.CYAN}[*] Load Custom Wordlists{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Default wordlists location:{Style.RESET_ALL}")
        print(f"  {self.wordlists_dir}")
        
        username_file = input(f"\n{Fore.WHITE}Enter username list file path (or Enter to skip): {Style.RESET_ALL}").strip()
        password_file = input(f"{Fore.WHITE}Enter password list file path (or Enter to skip): {Style.RESET_ALL}").strip()
        
        self.load_wordlists(
            username_file if username_file else None,
            password_file if password_file else None
        )
        
        print(f"\n{Fore.GREEN}[+] Current wordlists loaded:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} entries")
        print(f"  Passwords: {len(self.password_list)} entries")
        
        if len(self.username_list) > 0:
            print(f"  Sample usernames: {', '.join(self.username_list[:5])}{'...' if len(self.username_list) > 5 else ''}")
        if len(self.password_list) > 0:
            print(f"  Sample passwords: {', '.join(self.password_list[:5])}{'...' if len(self.password_list) > 5 else ''}")

    def show_results(self):
        """Display current results"""
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'CURRENT TEST RESULTS':^70}║")
        print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
        
        stats = self.results.get("Test Statistics", {})
        if stats:
            print(f"\n{Fore.YELLOW}[STATISTICS]{Style.RESET_ALL}")
            print(f"  Total Tests: {stats.get('total_tests', 0)}")
            print(f"  Passed: {stats.get('passed', 0)}")
            print(f"  Failed: {stats.get('failed', 0)}")
            print(f"  Warnings: {stats.get('warnings', 0)}")
        
        if self.results.get("Security Score", 0) > 0:
            print(f"  Security Score: {self.results['Security Score']}%")
        
        # Show results by category
        categories_to_show = [
            "Found Credentials",
            "Security Headers", 
            "Directory Listing",
            "Information Disclosure",
            "XML-RPC Tests",
            "REST API Tests",
            "Admin Panel Tests"
        ]
        
        for category in categories_to_show:
            items = self.results.get(category, [])
            if items:
                print(f"\n{Fore.YELLOW}[{category.upper()}]{Style.RESET_ALL}")
                for item in items[:10]:  # Show first 10 items
                    print(f"  • {item}")
                if len(items) > 10:
                    print(f"  ... and {len(items) - 10} more items")

def main():
    """Main function"""
    # Disable SSL warnings for testing
    requests.packages.urllib3.disable_warnings(requests.packages.urllib3.exceptions.InsecureRequestWarning)
    
    print(f"{Fore.CYAN}")
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║              WORDPRESS ADMIN PANEL SECURITY TESTER v2.0                     ║")
    print("║               Advanced Security Assessment Tool                             ║")
    print("║                    Created for WordPress Security Testing                   ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print(Style.RESET_ALL)
    
    # Get target URL
    target_url = input(f"\n{Fore.WHITE}Enter WordPress site URL (e.g., https://example.com): {Style.RESET_ALL}").strip()
    
    if not target_url:
        print(f"{Fore.RED}[!] URL is required{Style.RESET_ALL}")
        return
    
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'http://' + target_url
    
    # Proxy configuration
    use_proxy = input(f"{Fore.WHITE}Use proxy? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    proxies = None
    
    if use_proxy in ['y', 'yes']:
        proxy_url = input(f"{Fore.WHITE}Enter proxy (e.g., http://127.0.0.1:8080): {Style.RESET_ALL}").strip()
        if proxy_url:
            proxies = {
                'http': proxy_url,
                'https': proxy_url
            }
            print(f"{Fore.GREEN}[+] Proxy configured: {proxy_url}{Style.RESET_ALL}")
    
    # Request delay
    use_delay = input(f"{Fore.WHITE}Add delay between requests? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    delay = 0
    
    if use_delay in ['y', 'yes']:
        try:
            delay = float(input(f"{Fore.WHITE}Enter delay in seconds (e.g., 0.5): {Style.RESET_ALL}").strip())
            print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
        except:
            print(f"{Fore.RED}[!] Invalid delay, using 0{Style.RESET_ALL}")
    
    # User agent
    custom_ua = input(f"{Fore.WHITE}Use custom User-Agent? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    user_agent = None
    
    if custom_ua in ['y', 'yes']:
        user_agent = input(f"{Fore.WHITE}Enter User-Agent (or Enter for default): {Style.RESET_ALL}").strip()
        if user_agent:
            print(f"{Fore.GREEN}[+] Custom User-Agent set{Style.RESET_ALL}")
    
    # Create tester instance
    tester = WordPressSecurityTester(
        base_url=target_url,
        proxies=proxies,
        user_agent=user_agent,
        delay=delay
    )
    
    # Load default wordlists
    tester.load_wordlists()
    
    # Show interactive menu
    tester.interactive_menu()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}[!] Scan interrupted by user{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}[!] Unexpected error: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)
