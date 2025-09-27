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

# Test the basic case
print("=== Test 1: Basic aspiration ===")
aspiration_queue = []
consumption_queue = deque()
banner_stack = [2, 4]  # Stack: 4 on top, 2 below

# Add demonstrators
d0 = Demonstrator(0, 5, 10)
d1 = Demonstrator(1, 3, 5)
d2 = Demonstrator(2, 3, 7)
d3 = Demonstrator(3, 10, 50)

heapq.heappush(aspiration_queue, d0)
heapq.heappush(aspiration_queue, d1)
heapq.heappush(aspiration_queue, d2)
heapq.heappush(aspiration_queue, d3)

print(f"Initial queue: {[(d.id, d.energy, d.urgency) for d in aspiration_queue]}")
print(f"Banner stack: {banner_stack}")

# First aspiration attempt (should be d2)
demonstrator = heapq.heappop(aspiration_queue)
print(f"Trying aspiration for demonstrator {demonstrator.id} with energy {demonstrator.energy}")
banner_energy = banner_stack.pop()
demonstrator.energy -= banner_energy
print(f"After taking banner {banner_energy}: energy = {demonstrator.energy}")
if demonstrator.energy <= 0:
    print(f"Failed: {demonstrator.id}")
else:
    consumption_queue.append(demonstrator)
    print(f"Success: {demonstrator.energy}")

print(f"Consumption queue: {[(d.id, d.energy) for d in consumption_queue]}")

# Second aspiration attempt (should be d1)
demonstrator = heapq.heappop(aspiration_queue)
print(f"Trying aspiration for demonstrator {demonstrator.id} with energy {demonstrator.energy}")
banner_energy = banner_stack.pop()
demonstrator.energy -= banner_energy
print(f"After taking banner {banner_energy}: energy = {demonstrator.energy}")
if demonstrator.energy <= 0:
    print(f"Failed: {demonstrator.id}")
else:
    consumption_queue.append(demonstrator)
    print(f"Success: {demonstrator.energy}")

print(f"Consumption queue: {[(d.id, d.energy) for d in consumption_queue]}")

# Third aspiration attempt (should be d0)
demonstrator = heapq.heappop(aspiration_queue)
print(f"Trying aspiration for demonstrator {demonstrator.id} with energy {demonstrator.energy}")
# No more banners
print(f"No banners available, failed: {demonstrator.id}")

print(f"Final consumption queue: {[(d.id, d.energy) for d in consumption_queue]}")