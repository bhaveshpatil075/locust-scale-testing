from locust import HttpUser, task, between, events
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time
import urllib3
import json
import os

# Disable SSL warnings for self-signed certificates
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Prometheus metrics - Cleaner structure
REQUEST_COUNT = Counter('locust_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('locust_request_duration_seconds', 'Request duration in seconds', ['method', 'endpoint'], buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0])
ACTIVE_USERS = Gauge('locust_active_users', 'Number of active users')
REQUEST_RATE = Gauge('locust_request_rate', 'Requests per second')
ERROR_RATE = Gauge('locust_error_rate', 'Error rate percentage')

# Start Prometheus metrics server on port 8001 (with error handling)
try:
    start_http_server(8001)
except OSError as e:
    if "Address already in use" in str(e):
        print("⚠️  Prometheus metrics server port 8001 is already in use. Metrics will not be available.")
    else:
        print(f"⚠️  Failed to start Prometheus metrics server: {e}")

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
        print(f"🔧 User initialized - base_url: {self.client.base_url}")
        
        # Point to your real IIS application
        env_host = os.getenv('LOCUST_HOST', 'http://host.docker.internal')
        if not env_host.startswith(('http://', 'https://')):
            env_host = 'http://' + env_host
        
        # Set the host for the HttpUser
        self.host = env_host
        self.client.base_url = env_host
        print(f"🔧 User host set to: {self.host}")
        print(f"🔧 Client base_url set to: {self.client.base_url}")
        print(f"🔧 Testing your real IIS application at: {self.host}")

    def on_start(self):
        print(f"🔧 User on_start - host: {self.host}")
        print(f"🔧 User on_start - base_url: {self.client.base_url}")
        
        self._context = {}
    
    def context(self):
        return self._context

    @task
    def step_1(self):
        # Add some debugging
        print(f"🔧 Making request to: {self.client.base_url}/Wizer/Company/UpdateCompany")
        
        # Try a simpler approach without catch_response first
        try:
            response = self.client.put(
                "/Wizer/Company/UpdateCompany",
                headers={'Content-Type': 'application/json'},
                json={'id': 122, 'pId': 0, 'name': 'Bhavesh Patil t', 'description': 'A company known for its innovative products and iconic branding in cartoons and media.', 'enabled': True, 'UpdatedOn': '2025-09-23T08:44:44Z', 'success': True},
                name="UpdateCompany"
            )
            print(f"🔧 Response status: {response.status_code}")
            if response.status_code != 200:
                print(f"🔧 Response content: {response.text[:200]}")
        except Exception as e:
            print(f"🔧 Exception occurred: {type(e).__name__}: {str(e)}")
            # Re-raise the exception to let Locust handle it
            raise
