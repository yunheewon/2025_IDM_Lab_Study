from gurobipy import *
import random
import time
import math

# =====================================================
# 0. 파라미터 설정
#    - 단일 기계 스케줄링(Single Machine Scheduling)에서
#      총 지연시간(total tardiness)를 최소화하는 문제.
#    - SA와 휴리스틱(SPT/EDD)을 같은 인스턴스에서 비교하기 위한 코드.
# =====================================================
job_num         = 100      # 작업 개수
seed            = 42       # 랜덤 시드 (재현성을 위해 고정)
pt_min, pt_max  = 1, 20    # 처리시간 p_j 범위 (지금은 고정 데이터라 직접 사용하진 않음)
due_tightness   = 0.6      # 마감시간 생성에 쓰던 파라미터(현재는 사용 X, 설명용)
TIME_LIMIT_SEC  = 1800     # (참고용) Gurobi 30분 제한
TIME_LIMIT_LS   = 1800     # SA 등 휴리스틱도 30분 동안 실행하도록 맞추기 위한 시간 제한

random.seed(seed)

# =====================================================
# 1. 공통 Job 데이터 생성 (고정 인스턴스)
#    - 100개 작업에 대해 (job index, processing time p, due date d)를
#      미리 고정된 데이터로 사용
# =====================================================
jobs_data = [
    (1, 45, 532),
    (2, 12, 986),
    (3, 6, 994),
    (4, 22, 257),
    (5, 20, 434),
    (6, 19, 232),
    (7, 13, 523),
    (8, 11, 610),
    (9, 48, 474),
    (10, 39, 267),
    (11, 10, 416),
    (12, 42, 780),
    (13, 32, 935),
    (14, 7, 522),
    (15, 6, 417),
    (16, 10, 871),
    (17, 18, 711),
    (18, 19, 605),
    (19, 37, 858),
    (20, 43, 669),
    (21, 6, 346),
    (22, 40, 471),
    (23, 17, 342),
    (24, 50, 452),
    (25, 46, 962),
    (26, 49, 774),
    (27, 39, 751),
    (28, 31, 469),
    (29, 19, 964),
    (30, 33, 798),
    (31, 42, 638),
    (32, 22, 797),
    (33, 5, 608),
    (34, 15, 570),
    (35, 49, 424),
    (36, 32, 341),
    (37, 26, 721),
    (38, 22, 705),
    (39, 14, 293),
    (40, 18, 973),
    (41, 26, 248),
    (42, 11, 312),
    (43, 10, 356),
    (44, 29, 842),
    (45, 11, 363),
    (46, 27, 896),
    (47, 27, 632),
    (48, 43, 810),
    (49, 21, 265),
    (50, 7, 594),
    (51, 34, 590),
    (52, 39, 810),
    (53, 12, 679),
    (54, 29, 741),
    (55, 10, 457),
    (56, 40, 766),
    (57, 23, 211),
    (58, 45, 896),
    (59, 44, 938),
    (60, 28, 317),
    (61, 41, 898),
    (62, 17, 749),
    (63, 50, 968),
    (64, 9, 473),
    (65, 7, 987),
    (66, 47, 856),
    (67, 19, 548),
    (68, 23, 314),
    (69, 10, 500),
    (70, 19, 645),
    (71, 11, 361),
    (72, 29, 664),
    (73, 22, 203),
    (74, 34, 939),
    (75, 45, 936),
    (76, 28, 469),
    (77, 15, 712),
    (78, 28, 980),
    (79, 27, 382),
    (80, 18, 719),
    (81, 47, 308),
    (82, 22, 840),
    (83, 49, 505),
    (84, 48, 854),
    (85, 46, 719),
    (86, 9, 823),
    (87, 43, 403),
    (88, 45, 356),
    (89, 15, 582),
    (90, 39, 980),
    (91, 20, 365),
    (92, 15, 752),
    (93, 34, 997),
    (94, 29, 743),
    (95, 22, 200),
    (96, 45, 813),
    (97, 49, 531),
    (98, 40, 700),
    (99, 19, 219),
    (100, 48, 314),
]

# Job ID를 문자열로 표현 (J001 ~ J100)
jobs = [f"J{idx:03d}" for idx in range(1, len(jobs_data) + 1)]

# 처리시간 p_j, 마감시간 d_j를 딕셔너리로 매핑
p = {f"J{i:03d}": pt for i, pt, dd in jobs_data}
d = {f"J{i:03d}": dd for i, pt, dd in jobs_data}

# 인스턴스 정보 출력
print("=== Generated Jobs (고정 공통 데이터) ===")
for i, (idx, pt, dd) in enumerate(jobs_data, start=1):
    print(f"Job {idx}: p={pt}, d={dd}")
print()

# =====================================================
# 2. 총 Tardiness 계산 함수
#    - 주어진 순서(order)에 대해 C_j, T_j를 직접 계산
# =====================================================
def total_tardiness(order):
    """
    order: 작업 ID 리스트 (예: ['J001', 'J010', ...])
    반환값: 해당 순서에서의 총 tardiness Σ T_j
    """
    time_now = 0  # 현재까지의 누적 처리시간 (C_j 계산용)
    total = 0     # 총 tardiness

    for j in order:
        time_now += p[j]                     # job j 완료시간 C_j
        tard = max(0, time_now - d[j])       # T_j = max(0, C_j - d_j)
        total += tard

    return total

# =====================================================
# 3. 규칙 기반 휴리스틱: SPT / EDD
#    - SPT: 처리시간이 짧은 순서대로 정렬
#    - EDD: 마감시간이 이른 순서대로 정렬
#    - 둘 다 같은 인스턴스에서 baseline 비교용
# =====================================================
start_time_spt = time.time()
spt_order = sorted(jobs, key=lambda j: p[j])    # p_j 오름차순
spt_tt = total_tardiness(spt_order)
elapsed_spt = time.time() - start_time_spt

start_time_edd = time.time()
edd_order = sorted(jobs, key=lambda j: d[j])    # d_j 오름차순
edd_tt = total_tardiness(edd_order)
elapsed_edd = time.time() - start_time_edd

print("\n=== Heuristic Rules (Same Instance) ===")
print(f"SPT 총 Tardiness = {spt_tt},   시간 = {elapsed_spt:.4f} 초")
print(f"EDD 총 Tardiness = {edd_tt},   시간 = {elapsed_edd:.4f} 초")

# SPT와 EDD 중에서 더 좋은 해를 SA의 초기해로 사용
if spt_tt <= edd_tt:
    base_order = spt_order
    base_name = "SPT"
    base_cost = spt_tt
else:
    base_order = edd_order
    base_name = "EDD"
    base_cost = edd_tt

print(f"\n[Base Heuristic] {base_name} 기준 시작, 초기 Tardiness = {base_cost}")

# =====================================================
# 4. Local Search Primitive Functions
#    - swap, insert, block_reverse 연산 정의
#    - 여기서는 SA에서 이웃 생성용으로 사용
# =====================================================

def swap(order, i, j):
    """순서에서 i와 j 위치의 작업을 맞바꾸는 연산"""
    new_order = order[:]
    new_order[i], new_order[j] = new_order[j], new_order[i]
    return new_order

def swap_local_search(order):
    """
    - 모든 i<j 쌍을 탐색하면서, 개선되는 swap이 있으면 바로 적용
    - 더 이상 개선이 없을 때까지 반복
    """
    improved = True
    current_order = order[:]
    current_cost = total_tardiness(current_order)

    while improved:
        improved = False
        for i in range(len(current_order)):
            for j in range(i + 1, len(current_order)):
                new_order = swap(current_order, i, j)
                new_cost = total_tardiness(new_order)
                if new_cost < current_cost:
                    current_order = new_order
                    current_cost = new_cost
                    improved = True
    return current_order, current_cost

def insert(order, i, j):
    """i 위치의 job을 빼서 j 위치에 삽입하는 insert 연산"""
    if i == j:
        return order[:]
    new_order = order[:]
    task = new_order.pop(i)
    new_order.insert(j, task)
    return new_order

def insert_local_search(order):
    """
    - 모든 (i, j)쌍에 대해 insert 적용
    - 개선되는 move가 있으면 적용하며, 더 이상 개선 없을 때까지 반복
    """
    improved = True
    current_order = order[:]
    current_cost = total_tardiness(current_order)

    while improved:
        improved = False
        for i in range(len(current_order)):
            for j in range(len(current_order)):
                if i == j:
                    continue
                new_order = insert(current_order, i, j)
                new_cost = total_tardiness(new_order)
                if new_cost < current_cost:
                    current_order = new_order
                    current_cost = new_cost
                    improved = True
    return current_order, current_cost

def block_reverse(order, i, j):
    """구간 [i, j]를 통째로 뒤집는 block-reverse 연산"""
    if i >= j:
        return order[:]
    new_order = order[:]
    new_order[i:j+1] = reversed(new_order[i:j+1])
    return new_order

def block_reverse_local_search(order, min_block=2, max_block=10, max_iter=50):
    """
    - 길이가 [min_block, max_block]인 모든 구간을 뒤집어 보면서 개선 여부 확인
    - iter_cnt는 local search 내부 반복 횟수(무한루프 방지용)
    """
    current_order = order[:]
    current_cost = total_tardiness(current_order)
    n = len(current_order)

    iter_cnt = 0
    improved = True

    while improved and iter_cnt < max_iter:
        improved = False
        for i in range(n):
            for l in range(min_block, max_block + 1):
                j = i + l - 1
                if j >= n:
                    break
                new_order = block_reverse(current_order, i, j)
                new_cost = total_tardiness(new_order)
                if new_cost < current_cost:
                    current_order = new_order
                    current_cost = new_cost
                    improved = True
        iter_cnt += 1

    return current_order, current_cost

# =====================================================
# 5. SA용 이웃 생성 함수("neighborhood operator")
#    - swap / insert / block-reverse 중 하나를
#      랜덤하게 선택해서 딱 한 번만 적용
# =====================================================

def random_neighbor(order,
                    p_swap=1/3,
                    p_insert=1/3,
                    p_block=1/3,
                    max_block_len=10):
    
    n = len(order)
    new_order = order[:]  

    r = random.random()

    # ----- 1) swap -----
    if r < p_swap:
        i, j = random.sample(range(n), 2)
        new_order = swap(new_order, i, j)
        op_type = "swap"

    # ----- 2) insert -----
    elif r < p_swap + p_insert:
        i, j = random.sample(range(n), 2)
        new_order = insert(new_order, i, j)
        op_type = "insert"

    # ----- 3) block_reverse -----
    else:
        i = random.randint(0, n - 2)
        max_j = min(n - 1, i + max_block_len - 1)
        if max_j <= i:
            j = i + 1
        else:
            j = random.randint(i + 1, max_j)
        new_order = block_reverse(new_order, i, j)
        op_type = "block"

    return new_order, op_type

# =====================================================
# 6. Simulated Annealing (SA) 
#    - 현재 해와 이웃해를 비교하여 Metropolis 기준으로 수용/거부
#    - 온도 T를 점점 낮추면서 탐색 
# =====================================================

def simulated_annealing(
    init_order,
    T0=1000.0,          # 초기 온도 (높을수록 나쁜 해 수용 확률↑)
    Tmin=1e-3,          # 최소 온도 (이하가 되면 탐색 종료)
    alpha=0.99,         # 냉각률 (T <- alpha * T)
    time_limit_sec=TIME_LIMIT_LS  # 전체 탐색 시간 제한(30분)
):
    
    start_time = time.time()

    # 현재 해/ 비용
    current_order = init_order[:]
    current_cost = total_tardiness(current_order)

    # 지금까지 발견한 최적 해(S^B)와 비용(TC^B)
    best_order = current_order[:]
    best_cost = current_cost

    T = T0          # 현재 온도
    iter_cnt = 0    # 전체 iteration 카운트

    # 온도, 시간, 반복 횟수 조건이 모두 만족되는 동안 반복
    while (time.time() - start_time) < time_limit_sec:
        iter_cnt += 1

        # 1) 이웃 생성: swap / insert / block 중 하나를 랜덤으로 선택
        neighbor_order, op_type = random_neighbor(current_order)
        neighbor_cost = total_tardiness(neighbor_order)

        # 2) 비용 차이 Δ = f(new) - f(current)
        delta = neighbor_cost - current_cost

        # 3) 수용 여부 결정 (Metropolis 기준)
        if delta <= 0:
            # 더 좋은 해면 항상 수용
            current_order = neighbor_order
            current_cost = neighbor_cost
        else:
            # 더 나쁜 해는 exp(-Δ/T) 확률로 수용
            prob = math.exp(-delta / (T if T > 1e-9 else 1e-9))  # T가 너무 작을 때 0 나누기 방지용
            if random.random() < prob:
                current_order = neighbor_order
                current_cost = neighbor_cost

        # 4) 글로벌 베스트 해 갱신
        if current_cost < best_cost:
            best_order = current_order[:]
            best_cost = current_cost

        # 5) cooling schedule
        #    - job_num번(100번) iteration마다 온도를 한 번씩 감소
        if iter_cnt % job_num == 0:
            T *= alpha

    elapsed = time.time() - start_time
    return best_order, best_cost, elapsed, iter_cnt

# =====================================================
# 7. Simulated Annealing 실행 및 결과 출력
# =====================================================

print("\n=== Simulated Annealing (랜덤 연산자: swap / insert / block_reverse) ===")

# SA 초기해: 여기서는 EDD를 사용 (필요하면 base_order로 바꿔도 됨)
sa_init_order = base_order[:]

sa_best_order, sa_best_tt, sa_elapsed, sa_iter = simulated_annealing(
    sa_init_order,
    T0=1000.0,
    Tmin=1e-3,
    alpha=0.99,
    time_limit_sec=TIME_LIMIT_LS,
)

print(f"[SA] Tardiness = {sa_best_tt}, Time = {sa_elapsed:.2f} 초, Iter = {sa_iter}회")
