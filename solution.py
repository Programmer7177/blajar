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
        
        # Check if there's a banner
        if not self.banner_stack:
            # No banner available, demonstrator fails
            print(demonstrator.id)
            # Still need to reduce energy of all other demonstrators
            self._reduce_energy_all()
            return
        
        # Take banner from top of stack
        banner_energy = self.banner_stack.pop()
        demonstrator.energy -= banner_energy
        
        if demonstrator.energy <= 0:
            # Not enough energy, demonstrator leaves
            print(demonstrator.id)
        else:
            # Successfully gave aspiration, move to consumption queue
            self.consumption_queue.append(demonstrator)
            print(demonstrator.energy)
        
        # Reduce energy of all other demonstrators by 1
        self._reduce_energy_all()
    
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
        if not self.consumption_queue:
            print(-1)
            return
        
        demonstrator = self.consumption_queue.popleft()
        
        # Find highest energy consumption within range
        # Use binary search since consumptions are sorted
        left = bisect.bisect_left(self.consumptions, lower)
        right = bisect.bisect_right(self.consumptions, upper)
        
        if left >= right:
            # No consumption in range
            print(0)
        else:
            # Take highest energy consumption in range
            consumption_energy = self.consumptions[right - 1]
            demonstrator.energy += consumption_energy
            print(consumption_energy)
        
        # Return to aspiration queue
        heapq.heappush(self.aspiration_queue, demonstrator)
    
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
    
    def optimize_posters_simple(self, energy):
        """Command O: Find maximum effectiveness for poster selection"""
        return self._solve_poster_optimization(energy, return_indices=False)
    
    def optimize_posters_with_indices(self, energy):
        """Command P: Find maximum effectiveness and indices for poster selection"""
        return self._solve_poster_optimization(energy, return_indices=True)
    
    def _solve_poster_optimization(self, energy, return_indices=False):
        """Solve poster optimization using dynamic programming"""
        n = self.M
        
        # DP state: (index, consecutive_count, remaining_energy)
        # consecutive_count: 0 = no consecutive, 1 = one consecutive, 2 = two consecutive
        memo = {}
        
        def dp(i, consecutive, remaining_energy):
            if i >= n or remaining_energy <= 0:
                return 0, []
            
            if (i, consecutive, remaining_energy) in memo:
                return memo[(i, consecutive, remaining_energy)]
            
            # Option 1: Don't take this poster
            max_val, best_indices = dp(i + 1, 0, remaining_energy)
            
            # Option 2: Take this poster (if energy allows and not 3 consecutive)
            if remaining_energy >= self.poster_energies[i] and consecutive < 2:
                take_val, take_indices = dp(i + 1, consecutive + 1, remaining_energy - self.poster_energies[i])
                
                # Calculate effectiveness value
                if consecutive == 1:
                    # Second consecutive, half value
                    take_val += self.poster_values[i] // 2
                else:
                    # First or no consecutive, full value
                    take_val += self.poster_values[i]
                
                take_indices = [i] + take_indices
                
                if take_val > max_val or (take_val == max_val and take_indices < best_indices):
                    max_val = take_val
                    best_indices = take_indices
            
            memo[(i, consecutive, remaining_energy)] = (max_val, best_indices)
            return max_val, best_indices
        
        max_effectiveness, indices = dp(0, 0, energy)
        
        if return_indices:
            return max_effectiveness, sorted(indices)
        else:
            return max_effectiveness

def main():
    # Read input
    N, M, Q = map(int, input().split())
    consumptions = list(map(int, input().split()))
    poster_energies = list(map(int, input().split()))
    poster_values = list(map(int, input().split()))
    
    # Create simulation
    sim = Simulation(N, M, consumptions, poster_energies, poster_values)
    
    # Process queries
    for _ in range(Q):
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
        elif command == 'O':
            energy = int(query[1])
            result = sim.optimize_posters_simple(energy)
            print(result)
        elif command == 'P':
            energy = int(query[1])
            max_val, indices = sim.optimize_posters_with_indices(energy)
            print(max_val, end=' ')
            print(' '.join(map(str, indices)))

if __name__ == "__main__":
    main()