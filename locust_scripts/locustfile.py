from locust import HttpUser, task, between, events
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time

# Prometheus metrics - Cleaner structure
REQUEST_COUNT = Counter('locust_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('locust_request_duration_seconds', 'Request duration in seconds', ['method', 'endpoint'], buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0])
ACTIVE_USERS = Gauge('locust_active_users', 'Number of active users')
REQUEST_RATE = Gauge('locust_request_rate', 'Requests per second')
ERROR_RATE = Gauge('locust_error_rate', 'Error rate percentage')

# Start Prometheus metrics server on port 8002 (with error handling)
try:
    start_http_server(8002)
    print("Prometheus metrics server started on port 8002")
except OSError as e:
    if "Address already in use" in str(e):
        print("Port 8002 already in use, metrics server not started")
    else:
        raise e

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

    def on_start(self):
        # Shared context for correlation
        self._context = {}
    
    def context(self):
        return self._context

    @task
    def step_1(self):
        with self.client.post(
            "/Wizer/Authentication/Authenticate",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Length': '37', 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', 'Host': 'localhost', 'Origin': 'http://localhost', 'Referer': 'http://localhost/Wizer/Wizer/Logout', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data="email=admin&pass=wizer&language=en-US",
            cookies=None,
            catch_response=True,
            name="Authenticate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_2(self):
        with self.client.post(
            "/Wizer/Authentication/GetParticipations",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Length': '0', 'Host': 'localhost', 'Origin': 'http://localhost', 'Referer': 'http://localhost/Wizer/Wizer/Logout', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetParticipations"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_3(self):
        with self.client.post(
            "/Wizer/Authentication/GetApplications",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Length': '0', 'Host': 'localhost', 'Origin': 'http://localhost', 'Referer': 'http://localhost/Wizer/Wizer/Logout', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetApplications"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_4(self):
        with self.client.post(
            "/Wizer/Authentication/SelectParticipation",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Length': '55', 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', 'Host': 'localhost', 'Origin': 'http://localhost', 'Referer': 'http://localhost/Wizer/Wizer/Logout', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data="participationId=176282&application=Management&language=",
            cookies=None,
            catch_response=True,
            name="SelectParticipation"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_5(self):
        with self.client.get(
            "/Wizer/Application?fromGateway=false",
            headers={'Accept': 'text/html, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="Application"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_6(self):
        with self.client.post(
            "/Wizer/VoteAPI/GetOfflineInfo",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Length': '0', 'Host': 'localhost', 'Origin': 'http://localhost', 'Referer': 'http://localhost/Wizer', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetOfflineInfo"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_7(self):
        with self.client.get(
            "/Wizer/Authoring/templates/layout.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="layout.html"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_8(self):
        with self.client.get(
            "/Wizer/Authoring/templates/validator/validator.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="validator.html"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_9(self):
        with self.client.get(
            "/Wizer/Authoring/templates/management/management.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="management"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_10(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/eventSelector.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="eventSelector"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_11(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/assessorHomePage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessorHomePage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_12(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/sideBySidePageModal.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="sideBySidePageModal"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_13(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/assessorAgendaView.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessorAgendaView"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_14(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/createEvent.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="createEvent"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_15(self):
        with self.client.get(
            "/Wizer/Authoring/templates/collections/encodingSelector.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="encodingSelector"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_16(self):
        with self.client.get(
            "/Wizer/Authoring/templates/phonebank/phonebankHomePage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="phonebankHomePage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_17(self):
        with self.client.get(
            "/Wizer/Authoring/templates/phonebank/phonebankHomePageList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="phonebankHomePageList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_18(self):
        with self.client.get(
            "/Wizer/Authoring/templates/operator/operatorHomePage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="operatorHomePage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_19(self):
        with self.client.get(
            "/Wizer/Authoring/templates/operator/actionXmlTextbox.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="actionXmlTextbox"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_20(self):
        with self.client.get(
            "/Wizer/Authoring/templates/operator/fullScreenModalTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="fullScreenModalTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_21(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationHomePage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationHomePage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_22(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/timezoneList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="timezoneList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_23(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationSessionList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationSessionList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_24(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationSessionUsers.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationSessionUsers"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_25(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationBatchTemplates.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationBatchTemplates"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_26(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationBatchSessionTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationBatchSessionTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_27(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationModal.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationModal"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_28(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/registrationFilters.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="registrationFilters"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_29(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/RegistrationBatchSessionListTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="RegistrationBatchSessionListTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_30(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/sessions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="sessions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_31(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/sessionList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="sessionList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_32(self):
        with self.client.get(
            "/Wizer/Authoring/templates/adminOverview/adminOverviewSessionDetails.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="adminOverviewSessionDetails"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_33(self):
        with self.client.get(
            "/Wizer/Authoring/templates/adminOverview/adminOverviewPage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="adminOverviewPage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_34(self):
        with self.client.get(
            "/Wizer/Authoring/templates/adminOverview/adminOverviewUserList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="adminOverviewUserList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_35(self):
        with self.client.get(
            "/Wizer/Authoring/templates/adminOverview/adminOverviewFilter.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="adminOverviewFilter"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_36(self):
        with self.client.get(
            "/Wizer/Authoring/templates/cloudFront/cloudFrontPage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="cloudFrontPage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_37(self):
        with self.client.get(
            "/Wizer/Authoring/templates/cloudFront/cloudFrontUrls.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="cloudFrontUrls"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_38(self):
        with self.client.get(
            "/Wizer/Authoring/templates/template/templatePage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="templatePage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_39(self):
        with self.client.get(
            "/Wizer/Authoring/templates/company/company.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="company"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_40(self):
        with self.client.get(
            "/Wizer/Authoring/templates/header/leftMenu.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="leftMenu"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_41(self):
        with self.client.get(
            "/Wizer/Authoring/templates/management/importFile.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="importFile"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_42(self):
        with self.client.get(
            "/Wizer/Authoring/templates/management/confirmPage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="confirmPage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_43(self):
        with self.client.get(
            "/Wizer/Authoring/templates/management/loadingPage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="loadingPage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_44(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/addSession.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addSession"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_45(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/additionalInfoTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="additionalInfoTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_46(self):
        with self.client.get(
            "/Wizer/Authoring/templates/company/companySelector.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="companySelector"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_47(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/leadAssessorTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="leadAssessorTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_48(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/editSession.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="editSession"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_49(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/assessmentPhone.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentPhone"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_50(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/editCohort.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="editCohort"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_51(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/cohortParticipant.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="cohortParticipant"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_52(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/cohortParticipantTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="cohortParticipantTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_53(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/editDelivery.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="editDelivery"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_54(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/deliveryParticipant.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="deliveryParticipant"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_55(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/deliveryFacilitator.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="deliveryFacilitator"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_56(self):
        with self.client.get(
            "/Wizer/Authoring/templates/registration/deliveryParticipantTemplate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="deliveryParticipantTemplate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_57(self):
        with self.client.get(
            "/Wizer/Authoring/templates/models/user.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="user"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_58(self):
        with self.client.get(
            "/Wizer/Authoring/templates/models/permissionListInSessions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="permissionListInSessions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_59(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/userCreate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="userCreate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_60(self):
        with self.client.get(
            "/Wizer/Authoring/templates/operator/sectionList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="sectionList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_61(self):
        with self.client.get(
            "/Wizer/Authoring/templates/collections/sectionListPage.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="sectionListPage"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_62(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/sessionDetails.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="sessionDetails"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_63(self):
        with self.client.get(
            "/Wizer/Authoring/templates/models/company.tr.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="company.tr"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_64(self):
        with self.client.get(
            "/Wizer/Authoring/templates/company/companyCreate.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="companyCreate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_65(self):
        with self.client.get(
            "/Wizer/Authoring/templates/models/userProfile.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="userProfile"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_66(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/groupSelector.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="groupSelector"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_67(self):
        with self.client.get(
            "/Wizer/Authoring/templates/models/questionListInProfile.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="questionListInProfile"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_68(self):
        with self.client.get(
            "/Wizer/Authoring/templates/models/permissionListInProfile.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="permissionListInProfile"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_69(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/userNotifications.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="userNotifications"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_70(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/addTeam.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addTeam"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_71(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/addTeamAddUsers.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addTeamAddUsers"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_72(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/addTeamAddQuestions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addTeamAddQuestions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_73(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/addTestUsers.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addTestUsers"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_74(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/testUsers.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="testUsers"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_75(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/addTestAddUsers.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addTestAddUsers"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_76(self):
        with self.client.get(
            "/Wizer/Authoring/templates/users/addTestAddQuestions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="addTestAddQuestions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_77(self):
        with self.client.get(
            "/Wizer/EventAdmin/GetAllEventsWithPrivileges",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetAllEventsWithPrivileges"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_78(self):
        with self.client.get(
            "/Wizer/Authoring/templates/header/managementMenu.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="managementMenu"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_79(self):
        with self.client.get(
            "/Wizer/Authoring/templates/footer/footer.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="footer.html"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_80(self):
        with self.client.get(
            "/Wizer/EventAdmin/ExistsActionXml?actionName=managementhome&eventName={1}",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="ExistsActionXml"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_81(self):
        with self.client.get(
            "/Wizer/Management/LoggedInUser",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="LoggedInUser"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_82(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/experienceManagement.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="experienceManagement"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_83(self):
        with self.client.get(
            "/Wizer/Authoring/templates/collections/experienceManagementEvents.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="experienceManagementEvents"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_84(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/importZipDialog.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="importZipDialog"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_85(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/updateZipDialog.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="updateZipDialog"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_86(self):
        with self.client.get(
            "/Wizer/Authoring/templates/events/simpleAlertPopup.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="simpleAlertPopup"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_87(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/copyEvent.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="copyEvent"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_88(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/exportZipDialog.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="exportZipDialog"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_89(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_90(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentBasicData.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentBasicData"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_91(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/assessmentCapabilities.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentCapabilities"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_92(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/assessmentbehaviour.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentbehaviour"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_93(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/assessmentCapabilityMatrixOptions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentCapabilityMatrixOptions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_94(self):
        with self.client.get(
            "/Wizer/Authoring/templates/assessment/assessmentBehaviourOptions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentBehaviourOptions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_95(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentAssessors.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentAssessors"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_96(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentAssessorsOneAssessor.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentAssessorsOneAssessor"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_97(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentModuleExercise.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentModuleExercise"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_98(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentModuleGroups.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentModuleGroups"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_99(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentModuleGroup.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentModuleGroup"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_100(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentModules.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentModules"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_101(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/assessmentModule.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="assessmentModule"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_102(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/reporting.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="reporting"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_103(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/reportingList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="reportingList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_104(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/Language.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="Language"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_105(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/LanguageConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="LanguageConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_106(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/languageList.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="languageList"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_107(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notifications.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notifications"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_108(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationReports.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationReports"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_109(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_110(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationOverview.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationOverview"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_111(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationRecipients.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationRecipients"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_112(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationDistributionRules.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationDistributionRules"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_113(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationDistributionCondition.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationDistributionCondition"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_114(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationReportsData.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationReportsData"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_115(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/notificationTimeBasedVote.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="notificationTimeBasedVote"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_116(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/dataExport.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="dataExport"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_117(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/dataExportConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="dataExportConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_118(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/dataExportComposeNew.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="dataExportComposeNew"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_119(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/dataExportAddQuestions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="dataExportAddQuestions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_120(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/dataExportAddNewQuestions.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="dataExportAddNewQuestions"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_121(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/dataExportEventData.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="dataExportEventData"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_122(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/previewdataexport.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="previewdataexport"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_123(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/batchTemplates.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="batchTemplates"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_124(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/batchTemplatesConfig.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="batchTemplatesConfig"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_125(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/batchTemplatesPattern.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="batchTemplatesPattern"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_126(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/experienceConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="experienceConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_127(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/experienceSubsystemConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="experienceSubsystemConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_128(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/userExpiry.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="userExpiry"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_129(self):
        with self.client.get(
            "/Wizer/Authoring/templates/experienceManagement/experienceOtherConfiguration.dot.html?cacheId=23209",
            headers={'sec-ch-ua-platform': '"Windows"', 'Referer': 'http://localhost/Wizer/Authoring/', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0'},
            data=None,
            cookies=None,
            catch_response=True,
            name="experienceOtherConfiguration"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_130(self):
        with self.client.get(
            "/Wizer/EventAdmin/GetlLoggedinEvent",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetlLoggedinEvent"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_131(self):
        with self.client.get(
            "/Wizer/signalr/negotiate?clientProtocol=1.5&connectionData=%5B%7B%22name%22%3A%22wizerproxy%22%7D%5D&_=1758199270101",
            headers={'Accept': 'text/plain, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Type': 'application/json; charset=UTF-8', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="negotiate"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()
                        if "ConnectionToken" in data:
                            self._context["ConnectionToken"] = data.get("ConnectionToken")
                        if "ConnectionId" in data:
                            self._context["ConnectionId"] = data.get("ConnectionId")
                        if "uuid_2" in data:
                            self._context["uuid_2"] = data.get("uuid_2")

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_132(self):
        with self.client.get(
            "/Wizer/signalr/start?transport=webSockets&clientProtocol=1.5&connectionToken=7IDnTV6zt2rBWmOEeJWBYgxpAxTF5saNQu%2BY4r4JFwCq3gi87vd2kGCuxDbpHOyRkgh9%2FB66uvBkN41bb1KGr3K5SICy1KbvLv%2Bqrq7FWsowR4LTJRfV4lhqLvpHorT3&connectionData=%5B%7B%22name%22%3A%22wizerproxy%22%7D%5D&_=1758199270234",
            headers={'Accept': 'text/plain, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Content-Type': 'application/json; charset=UTF-8', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="start"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_133(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_134(self):
        with self.client.get(
            "/Wizer/Company/GetAllCompanys",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetAllCompanys"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_135(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bh&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_136(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bha&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_137(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhav&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_138(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhave&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_139(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhaves&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_140(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhavesh&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_141(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhavesh.&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_142(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhavesh.p&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_143(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserAdmin?start=0&total=20&filterBy=bhavesh.pa&sortBy=&sortOrder=",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserAdmin"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_144(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserProfile?userId=84469",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserProfile"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_145(self):
        with self.client.get(
            "/Wizer/UserAdmin/UserProfile?userId=72500",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="UserProfile"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_146(self):
        with self.client.get(
            "/Wizer/UserAdmin/GetGroups?participationId=173010&removeMine=true",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetGroups"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_147(self):
        with self.client.get(
            "/Wizer/UserAdmin/GetGroups?participationId=174451&removeMine=true",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="GetGroups"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")

    @task
    def step_148(self):
        with self.client.get(
            "/Wizer/UserAdmin/AllVotes?eventId=5786&participationId=174451",
            headers={'Accept': 'application/json, text/javascript, */*; q=0.01', 'Accept-Encoding': 'gzip, deflate, br, zstd', 'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8,mr;q=0.7', 'Connection': 'keep-alive', 'Host': 'localhost', 'Referer': 'http://localhost/Wizer/Authoring/', 'Sec-Fetch-Dest': 'empty', 'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin', 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36', 'X-Requested-With': 'XMLHttpRequest', 'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"', 'sec-ch-ua-mobile': '?0', 'sec-ch-ua-platform': '"Windows"'},
            data=None,
            cookies=None,
            catch_response=True,
            name="AllVotes"
        ) as resp:
            if resp.status_code == 200:
                content_type = resp.headers.get("Content-Type", "")
                if "application/json" in content_type:
                    try:
                        data = resp.json()
                        if "uuid_0" in data:
                            self._context["uuid_0"] = data.get("uuid_0")

                        resp.success()
                    except Exception:
                        resp.success()
                else:
                    resp.success()
            else:
                resp.failure(f"Step failed with status {resp.status_code}")
