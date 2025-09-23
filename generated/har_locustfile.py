from locust import HttpUser, task, between, events
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time
import urllib3
import json

# Disable SSL warnings for self-signed certificates
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Prometheus metrics - Cleaner structure
REQUEST_COUNT = Counter('locust_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('locust_request_duration_seconds', 'Request duration in seconds', ['method', 'endpoint'], buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0])
ACTIVE_USERS = Gauge('locust_active_users', 'Number of active users')
REQUEST_RATE = Gauge('locust_request_rate', 'Requests per second')
ERROR_RATE = Gauge('locust_error_rate', 'Error rate percentage')

# Start Prometheus metrics server on port 8000
start_http_server(8000)

# Custom metrics tracking
@events.request.add_listener
def track_request_metrics(request_type, name, response_time, response_length, response, context, exception, **kwargs):
    """Track custom metrics for Prometheus with cleaner endpoint names"""
    status = 'success' if exception is None else 'failure'
    method = request_type.upper() if request_type else 'UNKNOWN'

    # Clean up endpoint names - remove query parameters and cache IDs for cleaner metrics
    endpoint = name or 'unknown'
    if '?' in endpoint:
        endpoint = endpoint.split('?')[0]
    if '.dot.html' in endpoint:
        endpoint = endpoint.replace('.dot.html', '')
    if 'cacheId=' in endpoint:
        endpoint = endpoint.split('cacheId=')[0].rstrip('?&')

    REQUEST_COUNT.labels(method=method, endpoint=endpoint, status=status).inc()
    REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(response_time / 1000.0)

    # Update active users count
    if hasattr(context, 'environment') and hasattr(context.environment, 'runner'):
        ACTIVE_USERS.set(context.environment.runner.user_count)

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Initialize metrics on test start"""
    ACTIVE_USERS.set(0)

class RecordedUser(HttpUser):
    wait_time = between(1, 3)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Disable SSL verification for self-signed certificates
        self.client.verify = False

    def on_start(self):
        # Shared context for correlation
        self._context = {}
        
        # Test initial connection to provide early feedback
        try:
            with self.client.get("/", catch_response=True) as response:
                if response.status_code == 0:
                    print("⚠️  WARNING: Cannot connect to the target server. Please ensure the application is running and accessible.")
                elif response.status_code >= 400:
                    print(f"⚠️  WARNING: Server returned status {response.status_code}. Check if the application is properly configured.")
                else:
                    print("✅ Successfully connected to the target server.")
                response.success()  # Mark the test response as successful
        except Exception as e:
            print(f"⚠️  WARNING: Connection test failed - {str(e)}")
    
    def context(self):
        return self._context

    @task
    def step_1(self):
        try:
            with self.client.put(
                "/Wizer/Company/UpdateCompany",
                headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Length': '211', 'Content-Type': 'application/json', 'Host': 'localhost', 'Origin': 'http://localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
                data=json.dumps({'id': 122, 'pId': 0, 'name': 'Bhavesh Patil t', 'description': 'A company known for its innovative products and iconic branding in cartoons and media.', 'enabled': True, 'UpdatedOn': '2025-09-23T08:44:44Z', 'success': True}),
                cookies=None,
                catch_response=True,
                name="UpdateCompany"
            ) as resp:
                # Handle different response scenarios with meaningful error messages
                if resp.status_code == 0:
                    resp.failure("Connection failed - Server may be down or unreachable. Check if the target application is running and accessible.")
                elif resp.status_code == 200:
                    content_type = resp.headers.get("Content-Type", "")
                    if "application/json" in content_type:
                        try:
                            data = resp.json()

                            resp.success()
                        except Exception as e:
                            resp.failure(f"Failed to parse JSON response: {str(e)}")
                    else:
                        resp.success()
                elif resp.status_code == 404:
                    resp.failure(f"Endpoint not found (404) - The URL '{resp.url}' does not exist on the server.")
                elif resp.status_code == 500:
                    resp.failure(f"Internal server error (500) - The server encountered an error processing the request to '{resp.url}'.")
                elif resp.status_code == 401:
                    resp.failure(f"Unauthorized (401) - Authentication required for '{resp.url}'. Check credentials or session.")
                elif resp.status_code == 403:
                    resp.failure(f"Forbidden (403) - Access denied for '{resp.url}'. Check permissions.")
                elif resp.status_code == 400:
                    resp.failure(f"Bad request (400) - Invalid request to '{resp.url}'. Check request parameters.")
                elif resp.status_code >= 500:
                    resp.failure(f"Server error ({resp.status_code}) - The server is experiencing issues with '{resp.url}'.")
                elif resp.status_code >= 400:
                    resp.failure(f"Client error ({resp.status_code}) - Request failed for '{resp.url}'.")
                else:
                    resp.failure(f"Unexpected response status {resp.status_code} for '{resp.url}'.")
        except Exception as e:
            # Handle connection errors and other exceptions
            error_msg = ""
            if "ConnectionError" in str(type(e).__name__):
                error_msg = "Connection error - Unable to connect to the server. Check if the target application is running."
            elif "Timeout" in str(type(e).__name__):
                error_msg = "Request timeout - The server took too long to respond. Check server performance."
            elif "SSLError" in str(type(e).__name__):
                error_msg = "SSL error - Certificate or SSL configuration issue."
            else:
                error_msg = f"Unexpected error: {str(e)}"
            
            # Use Locust's events to report the failure
            events.request.fire(
                request_type="put",
                name="UpdateCompany",
                response_time=0,
                response_length=0,
                response=None,
                context=self,
                exception=e
            )
