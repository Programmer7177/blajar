import heapq
import bisect
from collections import deque

class Demonstrator:
    def __init__(self, id, energy, urgency):
        self.id = id
        self.energy = energy
        self.urgency = urgency
    
    def __lt__(self, other):
        # Priority: energy (ascending), urgency (descending), id (ascending)
        if self.energy != other.energy:
            return self.energy < other.energy
        if self.urgency != other.urgency:
            return self.urgency > other.urgency
        return self.id < other.id

class Simulation:
    def __init__(self, N, M, consumptions, poster_energies, poster_values):
        self.N = N
        self.M = M
        self.consumptions = consumptions  # Already sorted
        self.poster_energies = poster_energies
        self.poster_values = poster_values
        
        # Data structures
        self.aspiration_queue = []  # Priority queue
        self.consumption_queue = deque()  # FIFO queue
        self.banner_stack = []  # Stack (LIFO)
        self.demonstrator_count = 0
        self.demonstrators = {}  # id -> demonstrator object
        
    def add_demonstrator(self, energy, urgency):
        """Command A: Add new demonstrator to aspiration queue"""
        demonstrator = Demonstrator(self.demonstrator_count, energy, urgency)
        heapq.heappush(self.aspiration_queue, demonstrator)
        self.demonstrators[self.demonstrator_count] = demonstrator
        print(self.demonstrator_count)
        self.demonstrator_count += 1
    
    def try_aspiration(self):
        """Command B: Try to give aspiration"""
        if not self.aspiration_queue:
            print(-1)
            return
        
        demonstrator = heapq.heappop(self.aspiration_queue)
        print(f"DEBUG: Trying aspiration for demonstrator {demonstrator.id} with energy {demonstrator.energy}")
        
        # Check if there's a banner
        if not self.banner_stack:
            # No banner available, demonstrator fails
            print(demonstrator.id)
            # Still need to reduce energy of all other demonstrators
            self._reduce_energy_all()
            return
        
        # Take banner from top of stack
        banner_energy = self.banner_stack.pop()
        print(f"DEBUG: Taking banner with energy {banner_energy}")
        demonstrator.energy -= banner_energy
        print(f"DEBUG: Demonstrator energy after banner: {demonstrator.energy}")
        
        if demonstrator.energy <= 0:
            # Not enough energy, demonstrator leaves
            print(demonstrator.id)
        else:
            # Successfully gave aspiration, move to consumption queue
            self.consumption_queue.append(demonstrator)
            print(f"DEBUG: Moved to consumption queue, energy: {demonstrator.energy}")
            print(demonstrator.energy)
        
        # Reduce energy of all other demonstrators by 1
        print(f"DEBUG: Before energy reduction - aspiration: {len(self.aspiration_queue)}, consumption: {len(self.consumption_queue)}")
        self._reduce_energy_all()
        print(f"DEBUG: After energy reduction - aspiration: {len(self.aspiration_queue)}, consumption: {len(self.consumption_queue)}")
    
    def _reduce_energy_all(self):
        """Reduce energy of all demonstrators by 1, remove those with 0 or negative energy"""
        # Update aspiration queue
        new_aspiration_queue = []
        for demonstrator in self.aspiration_queue:
            demonstrator.energy -= 1
            if demonstrator.energy > 0:
                new_aspiration_queue.append(demonstrator)
        self.aspiration_queue = new_aspiration_queue
        heapq.heapify(self.aspiration_queue)
        
        # Update consumption queue
        new_consumption_queue = deque()
        for demonstrator in self.consumption_queue:
            demonstrator.energy -= 1
            if demonstrator.energy > 0:
                new_consumption_queue.append(demonstrator)
        self.consumption_queue = new_consumption_queue
    
    def take_consumption(self, lower, upper):
        """Command K: Take consumption from queue"""
        print(f"DEBUG: Taking consumption, queue size: {len(self.consumption_queue)}")
        if not self.consumption_queue:
            print(-1)
            return
        
        demonstrator = self.consumption_queue.popleft()
        print(f"DEBUG: Taking consumption for demonstrator {demonstrator.id} with energy {demonstrator.energy}")
        
        # Find highest energy consumption within range
        # Use binary search since consumptions are sorted
        left = bisect.bisect_left(self.consumptions, lower)
        right = bisect.bisect_right(self.consumptions, upper)
        
        print(f"DEBUG: Consumption range [{lower}, {upper}], found {right - left} items")
        
        if left >= right:
            # No consumption in range
            print(0)
        else:
            # Take highest energy consumption in range
            consumption_energy = self.consumptions[right - 1]
            demonstrator.energy += consumption_energy
            print(f"DEBUG: Taking consumption with energy {consumption_energy}, new energy: {demonstrator.energy}")
            print(consumption_energy)
        
        # Return to aspiration queue
        heapq.heappush(self.aspiration_queue, demonstrator)
        print(f"DEBUG: Returned demonstrator {demonstrator.id} to aspiration queue with energy {demonstrator.energy}")
    
    def add_banner(self, energy):
        """Command S: Add banner to stack"""
        self.banner_stack.append(energy)
        print(len(self.banner_stack))
    
    def leave_demonstration(self, id):
        """Command L: Demonstrator leaves"""
        if id not in self.demonstrators:
            print(-1)
            return
        
        demonstrator = self.demonstrators[id]
        
        # Check if in aspiration queue
        for i, d in enumerate(self.aspiration_queue):
            if d.id == id:
                self.aspiration_queue.pop(i)
                heapq.heapify(self.aspiration_queue)
                print(1, demonstrator.energy)
                return
        
        # Check if in consumption queue
        for i, d in enumerate(self.consumption_queue):
            if d.id == id:
                self.consumption_queue.remove(d)
                print(2, demonstrator.energy)
                return
        
        # Demonstrator not found in either queue
        print(-1)

def main():
    # Read input
    N, M, Q = map(int, input().split())
    consumptions = list(map(int, input().split()))
    poster_energies = list(map(int, input().split()))
    poster_values = list(map(int, input().split()))
    
    # Create simulation
    sim = Simulation(N, M, consumptions, poster_energies, poster_values)
    
    # Process queries
    for i in range(Q):
        query = input().split()
        command = query[0]
        
        if command == 'A':
            energy, urgency = map(int, query[1:])
            sim.add_demonstrator(energy, urgency)
        elif command == 'B':
            sim.try_aspiration()
        elif command == 'K':
            lower, upper = map(int, query[1:])
            sim.take_consumption(lower, upper)
        elif command == 'S':
            energy = int(query[1])
            sim.add_banner(energy)
        elif command == 'L':
            id = int(query[1])
            sim.leave_demonstration(id)

if __name__ == "__main__":
    main()