import random
import collections

SIMULATION_TIME = 1000
ARRIVAL_RATE = 0.8
SERVICE_RATE = 1.0

class Request:
    def __init__(self, arrival_time):
        self.arrival_time = arrival_time
        self.service_time = random.expovariate(SERVICE_RATE)

class Server:
    def __init__(self):
        self.current_request = None
        self.service_end_time = -1

    def is_busy(self):
        return self.current_request is not None

    def start_service(self, request, current_time):
        self.current_request = request
        self.service_end_time = current_time + request.service_time
        print(f"[{current_time:.2f}] Server started processing request that arrived at {request.arrival_time:.2f}. Finish time: {self.service_end_time:.2f}.")

    def end_service(self, current_time):
        print(f"[{current_time:.2f}] Server finished processing request that arrived at {self.current_request.arrival_time:.2f}.")
        completed_request = self.current_request
        self.current_request = None
        self.service_end_time = -1
        return completed_request

class Simulation:
    def __init__(self):
        self.server = Server()
        self.request_queue = collections.deque()
        self.current_time = 0
        self.next_arrival_time = random.expovariate(ARRIVAL_RATE)
        
        self.total_wait_time = 0
        self.requests_served = 0
        self.total_busy_time = 0

    def run(self):
        print("--- Simulation Started ---")
        
        while self.current_time < SIMULATION_TIME:
            server_event_time = self.server.service_end_time if self.server.is_busy() else float('inf')
            
            if self.next_arrival_time < server_event_time:
                self.handle_arrival()
            else:
                self.handle_departure()

        self.print_stats()

    def handle_arrival(self):
        self.current_time = self.next_arrival_time
        new_request = Request(self.current_time)
        print(f"[{self.current_time:.2f}] New request arrived. Service time: {new_request.service_time:.2f}.")

        if not self.server.is_busy():
            self.server.start_service(new_request, self.current_time)
        else:
            self.request_queue.append(new_request)
            print(f"[{self.current_time:.2f}] Server is busy. Request added to queue (queue size: {len(self.request_queue)}).")

        self.next_arrival_time = self.current_time + random.expovariate(ARRIVAL_RATE)

    def handle_departure(self):
        self.current_time = self.server.service_end_time
        
        completed_request = self.server.end_service(self.current_time)

        self.total_busy_time += completed_request.service_time
        
        self.requests_served += 1
        wait_time = (self.current_time - completed_request.service_time) - completed_request.arrival_time
        self.total_wait_time += wait_time

        if self.request_queue:
            next_request = self.request_queue.popleft()
            print(f"[{self.current_time:.2f}] Took new request from queue (queue size: {len(self.request_queue)}).")
            self.server.start_service(next_request, self.current_time)

    def print_stats(self):
        print("\n--- Simulation Finished ---")
        print(f"Total simulation time: {self.current_time:.2f}")
        print(f"Total requests served: {self.requests_served}")
        
        if self.requests_served > 0:
            avg_wait_time = self.total_wait_time / self.requests_served
            print(f"Average wait time in queue: {avg_wait_time:.2f}")
        else:
            print("No requests were served.")

        if self.current_time > 0:
            utilization = self.total_busy_time / self.current_time
            print(f"Average server utilization: {utilization:.2%}")

if __name__ == "__main__":
    simulation = Simulation()
    simulation.run()