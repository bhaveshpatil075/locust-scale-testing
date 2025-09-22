from locust import HttpUser, task, between

class CheckoutFlow(HttpUser):
    wait_time = between(1, 3)

    @task
    def checkout(self):
        # Example steps extracted from HAR
        self.client.get("/login")
        self.client.post("/cart/add", json={"item": "123"})
        self.client.post("/checkout", json={"payment": "card"})
