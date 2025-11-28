import itertools

jobs = [
    {"id": "A", "p": 3, "d": 2},
    {"id": "B", "p": 4, "d": 4},
    {"id": "C", "p": 2, "d": 5}
]

def total_tardiness(order):
    time = 0
    total = 0
    for j in order:
        time+=j["p"]
        tardiness = max(0, time-j["d"])
        total+= tardiness
    return total

best_order = min(itertools.permutations(jobs), key=total_tardiness)
best_tardiness = total_tardiness(best_order)

print("Best order:", [j["id"] for j in best_order])
print("Best total tardiness:", best_tardiness)
