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
        self.routing_logic = None

    def set_routing_logic(self, destinations, probabilities):
        self.routing_logic = {'destinations': destinations, 'probabilities': probabilities}

    def choose_next_stage(self):
        if not self.routing_logic:
            return None
        return random.choices(self.routing_logic['destinations'], self.routing_logic['probabilities'])[0]

class Simulation:
    def __init__(self, arrival_rate, stage_configs, simulation_time, verbose=False):
        self.arrival_rate = arrival_rate
        self.stage_configs = stage_configs
        self.simulation_time = simulation_time
        self.verbose = verbose
        
        self.current_time = 0.0
        self.event_calendar = []
        self.stages_list = []
        self.stages_by_name = {}
        self._create_stages()
        
        self.entities_completed = 0
        self.total_time_in_system = 0.0
        Entity._id_counter = 0

    def _create_stages(self):
        for config in self.stage_configs:
            stage = ProcessStage(
                config['name'], 
                config['mu'], 
                config.get('servers', 1)
            )
            self.stages_list.append(stage)
            self.stages_by_name[config['name']] = stage

        for config in self.stage_configs:
            current_stage = self.stages_by_name[config['name']]
            if 'routing' in config:
                destinations = []
                probabilities = []
                for route in config['routing']:
                    dest_obj = self.stages_by_name.get(route['destination_name'])
                    destinations.append(dest_obj)
                    probabilities.append(route['probability'])
                current_stage.set_routing_logic(destinations, probabilities)
    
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
        self.print_stats()

    def handle_arrival(self, stage_index, entity):
        if entity is None:
            new_entity = Entity(self.current_time)
            if self.verbose: print(f"[{self.current_time:.2f}] Entity {new_entity.id} CREATED...")
            self.schedule_event(random.expovariate(self.arrival_rate), "arrival", 0, None)
            entity_to_process = new_entity
        else:
            entity_to_process = entity
        
        stage = self.stages_list[stage_index]
        if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity_to_process.id} arrives at {stage.name}")
        if stage.num_busy_servers < stage.num_servers:
            stage.num_busy_servers += 1
            service_time = random.expovariate(stage.service_rate)
            self.schedule_event(service_time, "departure", stage_index, entity_to_process)
        else:
            stage.queue.append(entity_to_process)

    def handle_departure(self, stage_index, entity):
        stage = self.stages_list[stage_index]
        stage.num_busy_servers -= 1
        if self.verbose: print(f"[{self.current_time:.2f}] Entity {entity.id} departs from {stage.name}.")

        next_stage = stage.choose_next_stage()
        if next_stage is not None:
            next_stage_index = self.stages_list.index(next_stage)
            self.handle_arrival(next_stage_index, entity)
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

    def print_stats(self):
        print("\n--- Simulation Finished ---")
        print(f"Total time simulated: {self.current_time:.2f}")
        print(f"Total entities completed: {self.entities_completed}")
        if self.entities_completed > 0:
            avg_time = self.total_time_in_system / self.entities_completed
            print(f"Average time in system per entity: {avg_time:.2f}")

if __name__ == "__main__":
    complex_config = [
        {
            'name': 'Process 1', 'mu': 1.0, 'servers': 1,
            'routing': [
                {'destination_name': 'Process 2', 'probability': 0.8},
                {'destination_name': 'Process 3', 'probability': 0.2}
            ]
        },
        {
            'name': 'Process 2', 'mu': 0.9, 'servers': 2,
            'routing': [
                {'destination_name': 'Process 3', 'probability': 1.0}
            ]
        },
        {
            'name': 'Process 3', 'mu': 1.2, 'servers': 1,
            'routing': [
                {'destination_name': 'Process 1', 'probability': 0.15},
                {'destination_name': None, 'probability': 0.85}
            ]
        }
    ]
    
    sim = Simulation(arrival_rate=0.7, stage_configs=complex_config, simulation_time=2000.0, verbose=True)
    sim.run()