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

# 4. Insert 기반 로컬서치 
def insert(order, i, j):
    """i번째 작업을 꺼내 j 위치에 삽입 """
    if i == j:
        return order[:]  # 변화 없음
    new_order = order[:]  # 순서 복사 (원본 보호)
    task = new_order.pop(i)  # i번째 작업 꺼내기
    new_order.insert(j, task)  # j 위치에 삽입
    return new_order


def insert_local_search(order):
    """Insert 기반 Local Search: 개선이 없을 때까지 반복"""
    improved = True
    current_order = order[:]
    current_cost = total_tardiness(current_order)

    # 개선이 일어나는 동안 반복
    while improved:
        improved = False
        for i in range(len(order)):
            for j in range(len(order)):
                if i == j:
                    continue
                new_order = insert(current_order, i, j)
                new_cost = total_tardiness(new_order)

                # 개선되면 즉시 갱신
                if new_cost < current_cost:
                    current_order = new_order
                    current_cost = new_cost
                    improved = True  # 개선 발생 → while 한 바퀴 더
                    print(f"Insert ({i} → {j}) → 개선됨! 현재 Tardiness: {current_cost}")

    # 더 이상 개선이 없을 때 종료
    return current_order, current_cost


# 5. Insert 로컬서치 실행 (EDD에서 시작)
print("\n=== Insert Local Search (from EDD, 반복형) ===")
insert_order, insert_total = insert_local_search(edd_order)
print("Insert 후 순서 (앞 10개):", [j["id"] for j in insert_order[:10]])
print("총 Tardiness =", insert_total)
