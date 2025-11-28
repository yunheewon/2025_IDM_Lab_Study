import itertools

# Job 데이터 (4개)
jobs = [
    {"id": "A", "p": 3, "d": 4},
    {"id": "B", "p": 4, "d": 6},
    {"id": "C", "p": 2, "d": 7},
    {"id": "D", "p": 5, "d": 10}
]

# total tardiness 계산 함수
def total_tardiness(order):
    time = 0
    total = 0
    for j in order:
        time += j["p"]
        tardiness = max(0, time - j["d"])
        total += tardiness
    return total

#total tardiness가 가장 작은 최적해 찾기
best_order = min(itertools.permutations(jobs), key=total_tardiness) #작업순서
best_tardiness = total_tardiness(best_order) #최적해

print("Best order:", [j["id"] for j in best_order]) 
print("Best total tardiness:", best_tardiness)