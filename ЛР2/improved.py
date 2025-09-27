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
    def __init__(self, name, service_rate, num_servers=1):
        self.name = name
        self.service_rate = service_rate
        self.num_servers = num_servers
        self.queue = collections.deque()
        self.num_busy_servers = 0
        self.next_stage = None

    def set_next_stage(self, stage):
        self.next_stage = stage

class Simulation:
    def __init__(self, arrival_rate, stage_configs, simulation_time, verbose=False):
        self.arrival_rate = arrival_rate
        self.stage_configs = stage_configs
        self.simulation_time = simulation_time
        self.verbose = verbose
        
        self.current_time = 0.0
        self.event_calendar = []
        self.stages = self._create_stages()
        self.entities_completed = 0
        self.total_time_in_system = 0.0
        Entity._id_counter = 0

    def _create_stages(self):
        stages = []
        for config in self.stage_configs:
            stages.append(ProcessStage(
                config['name'], 
                config['mu'], 
                config.get('servers', 1)
            ))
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
            if self.verbose: print(f"[{self.current_time:.2f}] Entity {new_entity.id} CREATED...")
            self.schedule_event(random.expovariate(self.arrival_rate), "arrival", 0, None)
            entity_to_process = new_entity
        else:
            entity_to_process = entity
        
        stage = self.stages[stage_index]
        if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity_to_process.id} arrives at {stage.name} (Queue: {len(stage.queue)}, Busy servers: {stage.num_busy_servers}/{stage.num_servers})")

        if stage.num_busy_servers < stage.num_servers:
            stage.num_busy_servers += 1
            service_time = random.expovariate(stage.service_rate)
            self.schedule_event(service_time, "departure", stage_index, entity_to_process)
        else:
            stage.queue.append(entity_to_process)

    def handle_departure(self, stage_index, entity):
        stage = self.stages[stage_index]
        stage.num_busy_servers -= 1
        if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity.id} departs from {stage.name}.")

        if stage.next_stage:
            self.handle_arrival(stage_index + 1, entity)
        else:
            self.entities_completed += 1
            time_in_system = self.current_time - entity.arrival_time
            self.total_time_in_system += time_in_system
            if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity.id} DISPOSED.")
        
        if stage.queue:
            next_entity = stage.queue.popleft()
            stage.num_busy_servers += 1
            service_time = random.expovariate(stage.service_rate)
            self.schedule_event(service_time, "departure", stage_index, next_entity)

if __name__ == "__main__":
    single_server_config = [
        {'name': 'Process 1', 'mu': 1.0},
        {'name': 'Process 2', 'mu': 0.7, 'servers': 1},
        {'name': 'Process 3', 'mu': 1.0}
    ]
    
    multi_server_config = [
        {'name': 'Process 1', 'mu': 1.0},
        {'name': 'Process 2', 'mu': 0.7, 'servers': 2},
        {'name': 'Process 3', 'mu': 1.0}
    ]
    
    print("Running SINGLE-SERVER scenario for the bottleneck stage...")
    sim1 = Simulation(arrival_rate=0.65, stage_configs=single_server_config, simulation_time=2000.0)
    avg_time1 = sim1.run()
    print(f"\nResult for single-server bottleneck: Average time in system = {avg_time1:.2f}\n")

    print("Running MULTI-SERVER scenario for the bottleneck stage...")
    sim2 = Simulation(arrival_rate=0.65, stage_configs=multi_server_config, simulation_time=2000.0)
    avg_time2 = sim2.run()
    print(f"\nResult for multi-server bottleneck: Average time in system = {avg_time2:.2f}\n")