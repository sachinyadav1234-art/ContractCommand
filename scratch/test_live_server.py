import urllib.request
import urllib.parse
import http.cookiejar
import re

BASE_URL = 'http://127.0.0.1:8000'

def test_login(username, password):
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    
    # Get login page & CSRF token
    resp = opener.open(f'{BASE_URL}/login/')
    html = resp.read().decode('utf-8')
    match = re.search(r'name=["\']csrfmiddlewaretoken["\'] value=["\']([^"\']+)["\']', html)
    csrf = match.group(1) if match else ''
    
    # Submit login
    data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'username': username,
        'password': password
    }).encode('utf-8')
    
    post_req = urllib.request.Request(f'{BASE_URL}/login/', data=data, headers={'Referer': f'{BASE_URL}/login/'})
    post_resp = opener.open(post_req)
    
    # Check dashboard
    dash_resp = opener.open(f'{BASE_URL}/')
    dash_html = dash_resp.read().decode('utf-8')
    logged_in = ('Logout' in dash_html or username in dash_html) and 'Sign In' not in dash_html
    return logged_in, opener

def run_tests():
    roles = ['admin', 'proc_mgr', 'contract_mgr', 'finance_off', 'auditor', 'vendor_apex']
    for r in roles:
        ok, opener = test_login(r, 'DefenseSecure2026!')
        print(f"Role [{r:14}]: Login OK = {ok}")
        
    # Test specific pages with admin opener
    _, admin_opener = test_login('admin', 'DefenseSecure2026!')
    pages = [
        ('/', 'Dashboard'),
        ('/contracts/', 'Contracts List'),
        ('/procurement/requisitions/', 'Requisitions'),
        ('/vendors/', 'Vendors List'),
        ('/orders/', 'Orders List'),
        ('/invoices/', 'Invoices List'),
        ('/payments/', 'Payments List'),
        ('/approvals/', 'Approvals'),
        ('/audit/', 'DCAA Audit'),
        ('/reports/hub/', 'Reports Hub'),
        ('/api/docs/', 'Swagger UI'),
    ]
    print("\n--- Verifying Pages on Live Server ---")
    for path, label in pages:
        res = admin_opener.open(f'{BASE_URL}{path}')
        print(f"Page [{label:20} -> {path:30}]: Status {res.status}")

if __name__ == '__main__':
    run_tests()
