import json
from locust import HttpUser, task, between, events
from locust.env import Environment


class ApiUser(HttpUser):
    wait_time = between(1, 3)
    
    @task(10)
    def health_check(self):
        self.client.get("/health")
    
    @task(5)
    def list_machines(self):
        self.client.get("/machines")
    
    @task(3)
    def create_machine(self):
        machine_data = {
            "name": "Load Test Motor",
            "equipment_type": "electric motor",
            "manufacturer": "TestCo",
            "location": "Building A"
        }
        self.client.post("/machines", json=machine_data)
    
    @task(7)
    def swarm_diagnosis(self):
        diagnosis_request = {
            "query": "Abnormal vibration and temperature rise observed",
            "machine_id": "m-001",
            "include_report": False
        }
        self.client.post("/diagnose", json=diagnosis_request)
    
    @task(4)
    def list_diagnoses(self):
        self.client.get("/diagnoses")
    
    @task(2)
    def list_reports(self):
        self.client.get("/reports")


@events.init.add_listener
def on_locust_init(environment: Environment):
    pass


if __name__ == "__main__":
    from locust import run_single_user
    run_single_user(ApiUser)