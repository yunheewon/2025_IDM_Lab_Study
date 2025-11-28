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

# 4. Swap 기반 로컬서치 
def swap(order, i, j):
    new_order = order[:]
    new_order[i], new_order[j] = new_order[j], new_order[i]
    # order 리스트에서 i,j 번째 작업을 바꾼 새로운 순서 만들어서 반환
    return new_order

#반복 개선되는 동안 계속 swap 시도
def local_search(order): 
    improved = True #개선 여부
    current_order = order[:]  
    current_cost = total_tardiness(current_order)

    while improved:
        improved = False #이번 반복에서 개선됐는지 체크
        for i in range(len(order)):
            for j in range(i + 1, len(order)):
                new_order = swap(current_order, i, j) #i,j 자리 바꾼 순서 생성
                new_cost = total_tardiness(new_order) # 새 순서의 tardiness 계산
                
                # 더 좋은 해를 찾으면 업데이트
                if new_cost < current_cost: 
                    current_order = new_order #현재 해 갱신
                    current_cost = new_cost 
                    improved = True #개선 o
                    print(f"Swap ({i}, {j}) → 개선됨! 현재 Tardiness: {current_cost}")
        # while 반복: 더 이상 개선이 없으면 종료
    return current_order, current_cost

#  5. Swap 로컬서치 실행 (EDD에서 시작) 
print("\n=== Swap Local Search (from EDD) ===")
best_order, best_total = local_search(edd_order)
print("Swap 후 순서 (앞 10개):", [j["id"] for j in best_order[:10]])
print("총 Tardiness =", best_total)


