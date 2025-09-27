import random
import collections
import heapq

class Entity:
    _id_counter = 0
    def __init__(self, arrival_time):
        self.id = Entity._id_counter
        Entity._id_counter += 1
        self.arrival_time = arrival_time

class ProcessStage:
    def __init__(self, name, service_rate):
        self.name = name
        self.service_rate = service_rate
        self.queue = collections.deque()
        self.is_busy = False
        self.next_stage = None

    def set_next_stage(self, stage):
        self.next_stage = stage

class Simulation:
    def __init__(self, arrival_rate, service_rates, simulation_time, verbose=False):
        self.arrival_rate = arrival_rate
        self.service_rates_config = service_rates
        self.simulation_time = simulation_time
        self.verbose = verbose
        
        self.current_time = 0.0
        self.event_calendar = []
        self.stages = self._create_stages()
        self.entities_completed = 0
        self.total_time_in_system = 0.0
        Entity._id_counter = 0

    def _create_stages(self):
        stages = [ProcessStage(f"Process {i+1}", self.service_rates_config[i]) for i in range(len(self.service_rates_config))]
        for i in range(len(stages) - 1):
            stages[i].set_next_stage(stages[i+1])
        return stages

    def schedule_event(self, delay, event_type, stage_index, entity=None):
        heapq.heappush(self.event_calendar, (self.current_time + delay, event_type, stage_index, entity))

    def run(self):
        if self.verbose: print("--- Simulation Started ---")
        self.schedule_event(random.expovariate(self.arrival_rate), "arrival", 0, None)
        while self.event_calendar and self.current_time < self.simulation_time:
            time, event_type, stage_index, entity = heapq.heappop(self.event_calendar)
            self.current_time = time
            if event_type == "arrival": self.handle_arrival(stage_index, entity)
            elif event_type == "departure": self.handle_departure(stage_index, entity)
        
        if self.entities_completed > 0:
            return self.total_time_in_system / self.entities_completed
        return float('inf')

    def handle_arrival(self, stage_index, entity):
        if entity is None:
            new_entity = Entity(self.current_time)
            if self.verbose: print(f"[{self.current_time:.2f}] Entity {new_entity.id} CREATED and arrives at Process 1.")
            self.schedule_event(random.expovariate(self.arrival_rate), "arrival", 0, None)
            entity_to_process = new_entity
        else:
            entity_to_process = entity
            if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity.id} arrives at {self.stages[stage_index].name}.")
        
        stage = self.stages[stage_index]
        if not stage.is_busy:
            stage.is_busy = True
            service_time = random.expovariate(stage.service_rate)
            self.schedule_event(service_time, "departure", stage_index, entity_to_process)
        else:
            stage.queue.append(entity_to_process)

    def handle_departure(self, stage_index, entity):
        stage = self.stages[stage_index]
        if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity.id} departs from {stage.name}.")
        if stage.next_stage:
            self.handle_arrival(stage_index + 1, entity)
        else:
            self.entities_completed += 1
            time_in_system = self.current_time - entity.arrival_time
            self.total_time_in_system += time_in_system
            if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity.id} DISPOSED. Time in system: {time_in_system:.2f}.")
        if stage.queue:
            next_entity = stage.queue.popleft()
            service_time = random.expovariate(stage.service_rate)
            self.schedule_event(service_time, "departure", stage_index, next_entity)
        else:
            stage.is_busy = False

if __name__ == "__main__":
    experiments = {
        "Baseline Scenario":    {"lambda": 0.5, "mu": [0.8, 0.9, 0.7]},
        "Increased Load":       {"lambda": 0.65, "mu": [0.8, 0.9, 0.7]},
        "Bottleneck":           {"lambda": 0.8, "mu": [0.9, 0.75, 0.9]},
        "Process Optimization": {"lambda": 0.5, "mu": [0.8, 0.9, 0.9]}
    }
    
    results = []
    SIM_TIME = 2000.0
    
    for name, params in experiments.items():
        sim = Simulation(
            arrival_rate=params["lambda"],
            service_rates=params["mu"],
            simulation_time=SIM_TIME
        )
        avg_time = sim.run()
        results.append({
            "name": name,
            "lambda": params["lambda"],
            "mu": f"{params['mu'][0]}, {params['mu'][1]}, {params['mu'][2]}",
            "avg_time": f"{avg_time:.2f}"
        })

    print("| Experiment              | Arrival Rate (λ)  | Service Rates (μ1, μ2, μ3)                | Average Time in System (W) |")
    print("|-------------------------|-------------------|-------------------------------------------|----------------------------|")
    for res in results:
        print(f"| {res['name']:<23} | {res['lambda']:<17} | {res['mu']:<41} | {res['avg_time']:<26} |")