import random

# 1. 랜덤 잡 100개 생성 
random.seed(1)
job_num = 100
jobs = []
for i in range(job_num):
    p = random.randint(1, 10)        # 처리시간
    d = random.randint(50, 500)      # 납기
    jobs.append({"id": f"J{i+1}", "p": p, "d": d})

# 2. 총 Tardiness 계산 함수 
def total_tardiness(order):
    time, total = 0, 0
    for j in order:
        time += j["p"]
        tardiness = max(0, time - j["d"])
        total += tardiness
    return total

# 3. EDD / SPT 정렬 함수 
def get_d(jobs):
    return jobs["d"]

def get_p(jobs):
    return jobs["p"]

edd_order = sorted(jobs, key=get_d)
spt_order = sorted(jobs, key=get_p)

print("=== EDD ===")
EDD_total = total_tardiness(edd_order)
print("총 Tardiness =", EDD_total)

print("\n=== SPT ===")
SPT_total = total_tardiness(spt_order)
print("총 Tardiness =", SPT_total)

# 4. Block Reverse 기반 로컬서치 
def block_reverse(order, i, j):
    """i~j 구간을 뒤집은 새로운 순서 반환"""
    if i >= j:
        return order[:]
    new_order = order[:]
    new_order[i:j+1] = reversed(new_order[i:j+1])
    return new_order

def block_reverse_local_search(order, min_block=2, max_block=10):
    """Block Reverse Local Search: 개선될 때까지 반복"""
    current_order = order[:]
    current_cost = total_tardiness(current_order)
    n = len(order)
    improved = True

    while improved:
        improved = False
        for i in range(n):
            for l in range(min_block, max_block + 1):  # 블록 길이
                j = i + l - 1
                if j >= n:
                    continue
                new_order = block_reverse(current_order, i, j)
                new_cost = total_tardiness(new_order)

                if new_cost < current_cost:
                    current_order = new_order
                    current_cost = new_cost
                    improved = True
                    print(f"Block Reverse ({i}~{j}) → 개선됨! 현재 Tardiness: {current_cost}")
    return current_order, current_cost

# 5. Block Reverse 실행 (EDD에서 시작) 
print("\n=== Block Reverse Local Search (from EDD) ===")
block_order, block_total = block_reverse_local_search(edd_order, min_block=2, max_block=10)
print("Block Reverse 후 순서 (앞 10개):", [j["id"] for j in block_order[:10]])
print("총 Tardiness =", block_total)
