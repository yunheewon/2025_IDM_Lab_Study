from gurobipy import *
import random
import time

# =======================
# 파라미터
# =======================
job_num         = 100
seed            = 42
pt_min, pt_max  = 1, 20   # 처리시간 p 범위
due_tightness   = 0.6     # due 생성 조임 정도
TIME_LIMIT_SEC  = 1800    # Gurobi 30분 제한
TIME_LIMIT_LS   = 1800    # 로컬 서치용 30분 시간제한(구로비와 동등한 비교위해)
# =======================

random.seed(seed)

# =======================
# 1. 공통 Job 데이터 생성 (고정 인스턴스)
# =======================
# 고정된 100개 작업 (Job i: p, d)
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

# Job ID 리스트 (J001 ~ J100)
jobs = [f"J{idx:03d}" for idx in range(1, len(jobs_data) + 1)]

# 처리시간 p_j, 마감시간 d_j 딕셔너리로 매핑
p = {f"J{i:03d}": pt for i, pt, dd in jobs_data}
d = {f"J{i:03d}": dd for i, pt, dd in jobs_data}

# 생성된 Job 리스트 출력
print("=== Generated Jobs (고정 공통 데이터) ===")
for i, (idx, pt, dd) in enumerate(jobs_data, start=1):
    print(f"Job {idx}: p={pt}, d={dd}")
print()


# =======================
# 유틸 함수: 총 Tardiness 계산
# =======================
def total_tardiness(order):
    """order: 작업 ID 리스트 (예: ['J001', 'J010', ...])"""
    time_now = 0
    total = 0
    for j in order:
        time_now += p[j]
        tard = max(0, time_now - d[j])
        total += tard
    return total


# =======================
# 3. 규칙기반: SPT / EDD
# =======================
# SPT
start_time_spt = time.time()
spt_order = sorted(jobs, key=lambda j: p[j])
spt_tt = total_tardiness(spt_order)
elapsed_spt = time.time() - start_time_spt

# EDD
start_time_edd = time.time()
edd_order = sorted(jobs, key=lambda j: d[j])
edd_tt = total_tardiness(edd_order)
elapsed_edd = time.time() - start_time_edd

print("\n=== Heuristic Rules (Same Instance) ===")
print(f"SPT 총 Tardiness = {spt_tt},   시간 = {elapsed_spt:.4f} 초")
print(f"EDD 총 Tardiness = {edd_tt},   시간 = {elapsed_edd:.4f} 초")

# ----- 베이스 해 선택: SPT vs EDD 중 더 좋은 쪽 -----
if spt_tt <= edd_tt:
    base_order = spt_order
    base_name = "SPT"
    base_cost = spt_tt
else:
    base_order = edd_order
    base_name = "EDD"
    base_cost = edd_tt

print(f"\n[Base Heuristic] {base_name} 기준 시작, 초기 Tardiness = {base_cost}")

# =======================
# 4. Local Search Primitive Functions
# swap / insert / block-reverse 기본 연산
# =======================

def swap(order, i, j):
    new_order = order[:]
    new_order[i], new_order[j] = new_order[j], new_order[i]
    return new_order

def swap_local_search(order):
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
    if i == j:
        return order[:]
    new_order = order[:]
    task = new_order.pop(i)
    new_order.insert(j, task)
    return new_order

def insert_local_search(order):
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
    if i >= j:
        return order[:]
    new_order = order[:]
    new_order[i:j+1] = reversed(new_order[i:j+1])
    return new_order

def block_reverse_local_search(order, min_block=2, max_block=10, max_iter=50):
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


# =======================
# 5. Time-limited Local Search (Random Restarts)
# Gurobi와 공정한 비교를 위한 로컬서치를 30분동안 반복하는 구조
# 매 iteration에서 초기해를 랜덤하게 다시 만들고,
# 해당 초기해에서 로컬 서치를 완전히 수렴할 때까지 실행
# 더 좋은 해가 나오면 갱신
# =======================
def random_perturb(order, num_swaps=5):
    """현재 해 주변에서 몇 번만 swap해서 '근처 해'를 만드는 함수"""
    new = order[:]
    n = len(new)
    for _ in range(num_swaps):
        i, j = random.sample(range(n), 2)
        new[i], new[j] = new[j], new[i]
    return new


def time_limited_local_search(ls_func, base_order, time_limit_sec=TIME_LIMIT_LS, use_random_restart=True):
    start_time = time.time()

    # 현재까지 발견한 가장 좋은 해 = 베이스 해
    best_order = base_order[:]
    best_cost = total_tardiness(best_order)
    iter_cnt = 0

    while time.time() - start_time < time_limit_sec:

        if iter_cnt == 0:
            # 첫 번째 반복: 베이스 해(예: SPT) 그대로에서 시작
            current_order = base_order[:]
        else:
            if use_random_restart:
                # 이후 반복: 지금까지 제일 좋은 해 주변을 약간 섞어서 시작
                current_order = random_perturb(best_order, num_swaps=5)
            else:
                current_order = best_order[:]

        # 선택한 초기해에서 로컬서치를 '완전히 수렴'할 때까지 실행
        local_order, local_cost = ls_func(current_order)

        # 더 좋은 해를 찾으면 갱신
        if local_cost < best_cost:
            best_order = local_order
            best_cost = local_cost

        iter_cnt += 1

    elapsed = time.time() - start_time
    return best_order, best_cost, elapsed, iter_cnt


# =======================
# 6. 실행 — Time-limited LocalSearch
# =======================

print("\n=== Time-limited Local Search (Random Restarts, from EDD) ===")
print(f"로컬서치 시간 제한 = {TIME_LIMIT_LS} 초")

# 1) Swap LS
tls_swap_order, tls_swap_tt, tls_swap_elapsed, tls_swap_iter = time_limited_local_search(
    swap_local_search,
    base_order,
    time_limit_sec=TIME_LIMIT_LS,
    use_random_restart=True,
)
print(f"[TL Swap LS]   Tardiness = {tls_swap_tt},   Time = {tls_swap_elapsed:.2f} 초, 반복 = {tls_swap_iter}회")

# 2) Insert LS
tls_insert_order, tls_insert_tt, tls_insert_elapsed, tls_insert_iter = time_limited_local_search(
    insert_local_search,
    base_order,
    time_limit_sec=TIME_LIMIT_LS,
    use_random_restart=True,
)
print(f"[TL Insert LS] : Tardiness = {tls_insert_tt}, Time = {tls_insert_elapsed:.2f} 초, 반복 = {tls_insert_iter}회")

# 3) Block Reverse LS
tls_block_order, tls_block_tt, tls_block_elapsed, tls_block_iter = time_limited_local_search(
    lambda order: block_reverse_local_search(order, min_block=2, max_block=10, max_iter=50),
    base_order,
    time_limit_sec=TIME_LIMIT_LS,
    use_random_restart=True,
)
print(f"[TL Block LS]  : Tardiness = {tls_block_tt},  Time = {tls_block_elapsed:.2f} 초, 반복 = {tls_block_iter}회")


# =======================
# 7. 최종 요약
# =======================
# print("\n================ Summary (Same 100-Job Instance) ================")
# if gurobi_tt is not None:
#     print(f"Gurobi          : Tardiness = {gurobi_tt:.2f},  Time = {elapsed_gurobi:.2f} 초, Status = {m.status}")
# else:
#     print("Gurobi          : 해를 찾지 못함")

print(f"SPT Heuristic   : Tardiness = {spt_tt},    Time = {elapsed_spt:.4f} 초")
print(f"EDD Heuristic   : Tardiness = {edd_tt},    Time = {elapsed_edd:.4f} 초")

print(f"[TL Swap LS]    : Tardiness = {tls_swap_tt},   Time = {tls_swap_elapsed:.2f} 초, 반복 = {tls_swap_iter}회")
print(f"[TL Insert LS]  : Tardiness = {tls_insert_tt}, Time = {tls_insert_elapsed:.2f} 초, 반복 = {tls_insert_iter}회")
print(f"[TL Block LS]   : Tardiness = {tls_block_tt},  Time = {tls_block_elapsed:.2f} 초, 반복 = {tls_block_iter}회")
print("===============================================================")
