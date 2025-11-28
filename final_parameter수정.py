from gurobipy import *
import random
import time
import math
import matplotlib.pyplot as plt

# =====================================================
# 0. 공통 파라미터
# =====================================================
job_num         = 100
seed            = 42
pt_min, pt_max  = 1, 20
due_tightness   = 0.6
TIME_LIMIT_SEC  = 600  # Gurobi 시간 제한 (초)
TIME_LIMIT_LS   = 600   # 휴리스틱/메타휴리스틱 시간 제한 (초)

random.seed(seed)

# =====================================================
# 1. 공통 Job 데이터 (고정 인스턴스)
#   - job_id는 1 ~ 100 의 정수로 통일
# =====================================================
jobs_data = [
        (0, 82, 1816),
        (1, 15, 2597),
        (2, 4, 3555),
        (3, 95, 1883),
        (4, 36, 2582),
        (5, 32, 3154),
        (6, 29, 2477),
        (7, 18, 2170),
        (8, 95, 3088),
        (9, 14, 1118),
        (10, 87, 2200),
        (11, 95, 2621),
        (12, 70, 3347),
        (13, 12, 1897),
        (14, 76, 2332),
        (15, 55, 1893),
        (16, 5, 751),
        (17, 4, 2453),
        (18, 12, 2163),
        (19, 28, 2091),
        (20, 30, 3306),
        (21, 65, 3481),
        (22, 78, 1134),
        (23, 4, 2117),
        (24, 72, 1473),
        (25, 26, 2914),
        (26, 92, 629),
        (27, 84, 4584),
        (28, 90, 3059),
        (29, 70, 3171),
        (30, 54, 2504),
        (31, 29, 826),
        (32, 58, 2721),
        (33, 76, 2839),
        (34, 36, 1980),
        (35, 1, 1450),
        (36, 98, 1623),
        (37, 21, 3172),
        (38, 90, 1837),
        (39, 55, 2569),
        (40, 44, 605),
        (41, 36, 1806),
        (42, 20, 2274),
        (43, 28, 2081),
        (44, 98, 3463),
        (45, 44, 1545),
        (46, 14, 2532),
        (47, 12, 1707),
        (48, 49, 2316),
        (49, 13, 2906),
        (50, 46, 3749),
        (51, 45, 2472),
        (52, 78, 2032),
        (53, 34, 306),
        (54, 6, 2518),
        (55, 94, 1477),
        (56, 59, 3341),
        (57, 69, 3153),
        (58, 16, 2974),
        (59, 49, 1631),
        (60, 11, 2694),
        (61, 71, 3194),
        (62, 38, 3510),
        (63, 81, 4160),
        (64, 80, 4058),
        (65, 47, 1590),
        (66, 74, 1678),
        (67, 25, 1895),
        (68, 91, 3036),
        (69, 9, 2945),
        (70, 6, 3917),
        (71, 85, 2309),
        (72, 30, 2485),
        (73, 99, 3049),
        (74, 38, 2144),
        (75, 11, 2309),
        (76, 30, 2275),
        (77, 13, 955),
        (78, 49, 3441),
        (79, 36, 2306),
        (80, 59, 3287),
        (81, 82, 3295),
        (82, 47, 2908),
        (83, 21, 2284),
        (84, 48, 1348),
        (85, 46, 2252),
        (86, 27, 4273),
        (87, 86, 2029),
        (88, 35, 2486),
        (89, 90, 1198),
        (90, 88, 2255),
        (91, 83, 1645),
        (92, 10, 2073),
        (93, 78, 1750),
        (94, 82, 3166),
        (95, 22, 1918),
        (96, 69, 2449),
        (97, 94, 2742),
        (98, 32, 3472),
        (99, 21, 2581),

]

jobs = [jid for (jid, _, _) in jobs_data]  # [1, 2, ..., 100]
p = {jid: proc for (jid, proc, due) in jobs_data}
d = {jid: due  for (jid, proc, due) in jobs_data}

sum_p = sum(p.values())
M = sum_p

print("=== Generated Jobs (고정 공통 데이터) ===")
for jid, proc, due in jobs_data:
    print(f"Job {jid}: p={proc}, d={due}")
print()

# =====================================================
# 총 Tardiness 계산
# =====================================================
def total_tardiness(sequence, p, d):
    t = 0
    total_T = 0
    for j in sequence:
        t += p[j]
        Tj = max(0, t - d[j])
        total_T += Tj
    return total_T


# =====================================================
# 2. Gurobi 모델 (Single Machine Total Tardiness)
# =====================================================
gurobi_log = []  # (time, obj)

def gurobi_callback(model, where):
    if where == GRB.Callback.MIPSOL:
        runtime = model.cbGet(GRB.Callback.RUNTIME)
        obj = model.cbGet(GRB.Callback.MIPSOL_OBJ)
        gurobi_log.append((runtime, obj))
        if runtime - gurobi_callback.last_print_time >= 60 or len(gurobi_log) == 1:
            print(f"[Gurobi] {runtime:.2f} sec, incumbent = {obj:.2f}")
            gurobi_callback.last_print_time = runtime

gurobi_callback.last_print_time = 0.0

m = Model("Single_Machine_Tardiness")
m.Params.TimeLimit = TIME_LIMIT_SEC

# 변수: 순서 y[i,j], 완료시간 C[j], 지연시간 T[j]
y = m.addVars(jobs, jobs, vtype=GRB.BINARY, name="y")
for j in jobs:
    y[j, j].ub = 0

C = m.addVars(jobs, vtype=GRB.CONTINUOUS, name="C")
T = m.addVars(jobs, vtype=GRB.CONTINUOUS, name="T")

# 목적함수
m.setObjective(quicksum(T[j] for j in jobs), GRB.MINIMIZE)

# 1) 완료시간 정의
for j in jobs:
    m.addConstr(
        C[j] == p[j] + quicksum(p[i] * y[i, j] for i in jobs if i != j),
        name=f"completion[{j}]"
    )

# 2) 쌍별 순서
for i in jobs:
    for j in jobs:
        if i != j:
            m.addConstr(y[i, j] + y[j, i] == 1, name=f"precedence[{i},{j}]")

# 3) 비겹침 Big-M 제약
for i in jobs:
    for j in jobs:
        if i == j:
            continue
        m.addConstr(
            C[i] <= C[j] - p[j] + M * (1 - y[i, j]),
            name=f"nonoverlap1[{i},{j}]"
        )
        m.addConstr(
            C[j] <= C[i] - p[i] + M * (y[i, j]),
            name=f"nonoverlap2[{i},{j}]"
        )

# 4) Tardiness 정의
for j in jobs:
    m.addConstr(T[j] >= C[j] - d[j], name=f"tard1[{j}]")
    m.addConstr(T[j] >= 0,          name=f"tard2[{j}]")

print("\n=== Gurobi Optimize ===")
start_time_gurobi = time.time()
m.optimize(gurobi_callback)
elapsed_gurobi = time.time() - start_time_gurobi

gurobi_tt = None
gurobi_order = None

print("\n=== Gurobi Result ===")
if m.status in [GRB.OPTIMAL, GRB.TIME_LIMIT, GRB.SUBOPTIMAL]:
    if m.status == GRB.OPTIMAL:
        print("최적해를 찾았습니다.")
    elif m.status == GRB.TIME_LIMIT:
        print("시간 제한 내에서 최선해를 찾았습니다.")
    else:
        print("부분 최적해(또는 허용 가능한 해)를 찾았습니다.")

    gurobi_tt = m.ObjVal
    print(f"Gurobi 총 Tardiness = {gurobi_tt:.2f}")
    print(f"Gurobi 계산 시간 = {elapsed_gurobi:.2f} 초")

    gurobi_order = sorted(jobs, key=lambda j: C[j].X)
    print("Gurobi 순서 (앞 20개):", " → ".join(map(str, gurobi_order[:20])))

    # 혹시 로그가 비어있으면 최종 값이라도 넣어두기
    if not gurobi_log:
        gurobi_log.append((elapsed_gurobi, gurobi_tt))
else:
    print("해를 찾지 못했거나 문제가 발생했습니다. Status:", m.status)


# =====================================================
# 3. 규칙 기반 휴리스틱: SPT / EDD
# =====================================================
print("\n=== Heuristic Rules (Same Instance) ===")

start_time_spt = time.time()
spt_order = sorted(jobs, key=lambda j: p[j])
spt_tt = total_tardiness(spt_order, p, d)
elapsed_spt = time.time() - start_time_spt

start_time_edd = time.time()
edd_order = sorted(jobs, key=lambda j: d[j])
edd_tt = total_tardiness(edd_order, p, d)
elapsed_edd = time.time() - start_time_edd

print(f"SPT 총 Tardiness = {spt_tt},   시간 = {elapsed_spt:.4f} 초")
print(f"EDD 총 Tardiness = {edd_tt},   시간 = {elapsed_edd:.4f} 초")

# SPT/EDD 성능 로그(그래프용) – 시간 0에서 값 고정
spt_log = [(0.0, spt_tt)]
edd_log = [(0.0, edd_tt)]

# SA, LS 초기 기준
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
# 4. Local Search 기본 연산 (swap / insert / block_reverse)
# =====================================================
def swap(order, i, j):
    new_order = order[:]
    new_order[i], new_order[j] = new_order[j], new_order[i]
    return new_order

def swap_local_search(order, p, d):
    improved = True
    current_order = order[:]
    current_cost = total_tardiness(current_order, p, d)

    while improved:
        improved = False
        for i in range(len(current_order)):
            for j in range(i + 1, len(current_order)):
                new_order = swap(current_order, i, j)
                new_cost = total_tardiness(new_order, p, d)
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

def insert_local_search(order, p, d):
    improved = True
    current_order = order[:]
    current_cost = total_tardiness(current_order, p, d)

    while improved:
        improved = False
        for i in range(len(current_order)):
            for j in range(len(current_order)):
                if i == j:
                    continue
                new_order = insert(current_order, i, j)
                new_cost = total_tardiness(new_order, p, d)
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

def block_reverse_local_search(order, p, d, min_block=2, max_block=10, max_iter=50):
    current_order = order[:]
    current_cost = total_tardiness(current_order, p, d)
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
                new_cost = total_tardiness(new_order, p, d)
                if new_cost < current_cost:
                    current_order = new_order
                    current_cost = new_cost
                    improved = True
        iter_cnt += 1

    return current_order, current_cost


# =====================================================
# 5. Time-limited Local Search (Random Restarts)
#   - swap / insert / block LS를 30분 동안 여러 번 재시작
#   - 개선될 때마다 로그 저장 + 간단 출력
# =====================================================
def time_limited_local_search(ls_func, base_order, p, d,
                              time_limit_sec=TIME_LIMIT_LS,
                              use_random_restart=True,
                              name="LS"):
    start_time = time.time()

    best_order = base_order[:]
    best_cost = total_tardiness(best_order, p, d)
    iter_cnt = 0

    log = [(0.0, best_cost)]
    last_print = 0.0

    while time.time() - start_time < time_limit_sec:
        if use_random_restart:
            current_order = base_order[:]
            random.shuffle(current_order)
        else:
            current_order = base_order[:]

        local_order, local_cost = ls_func(current_order, p, d)

        if local_cost < best_cost:
            best_order = local_order
            best_cost = local_cost
            elapsed = time.time() - start_time
            log.append((elapsed, best_cost))
            if elapsed - last_print >= 60 or len(log) == 2:
                print(f"[{name}] {elapsed:.2f} sec, best = {best_cost}")
                last_print = elapsed

        iter_cnt += 1

    elapsed_total = time.time() - start_time
    return best_order, best_cost, elapsed_total, iter_cnt, log


print("\n=== Time-limited Local Search (Random Restarts, from base heuristic) ===")
print(f"로컬서치 시간 제한 = {TIME_LIMIT_LS} 초")

tls_swap_order, tls_swap_tt, tls_swap_elapsed, tls_swap_iter, swap_log = time_limited_local_search(
    swap_local_search,
    base_order,
    p, d,
    time_limit_sec=TIME_LIMIT_LS,
    use_random_restart=True,
    name="Swap LS",
)
print(f"[TL Swap LS]   Tardiness = {tls_swap_tt},   Time = {tls_swap_elapsed:.2f} 초, 반복 = {tls_swap_iter}회")

tls_insert_order, tls_insert_tt, tls_insert_elapsed, tls_insert_iter, insert_log = time_limited_local_search(
    insert_local_search,
    base_order,
    p, d,
    time_limit_sec=TIME_LIMIT_LS,
    use_random_restart=True,
    name="Insert LS",
)
print(f"[TL Insert LS] Tardiness = {tls_insert_tt}, Time = {tls_insert_elapsed:.2f} 초, 반복 = {tls_insert_iter}회")

tls_block_order, tls_block_tt, tls_block_elapsed, tls_block_iter, block_log = time_limited_local_search(
    lambda order, p, d: block_reverse_local_search(order, p, d, min_block=2, max_block=10, max_iter=50),
    base_order,
    p, d,
    time_limit_sec=TIME_LIMIT_LS,
    use_random_restart=True,
    name="Block LS",
)
print(f"[TL Block LS]  Tardiness = {tls_block_tt},  Time = {tls_block_elapsed:.2f} 초, 반복 = {tls_block_iter}회")


# =====================================================
# 6. Iterated Greedy (IG) – destruction & construction
# =====================================================
def initial_solution(jobs_data, rule="EDD"):
    if rule == "SPT":
        seq = sorted(jobs_data, key=lambda x: (x[1], x[0]))
    else:
        seq = sorted(jobs_data, key=lambda x: (x[2], x[0]))
    return [jid for (jid, _, _) in seq]

init_spt = initial_solution(jobs_data, "SPT")
init_edd = initial_solution(jobs_data, "EDD")

cost_spt_ig = total_tardiness(init_spt, p, d)
cost_edd_ig = total_tardiness(init_edd, p, d)

if cost_spt_ig <= cost_edd_ig:
    init_seq = init_spt
    init_cost = cost_spt_ig
    init_rule = "SPT"
else:
    init_seq = init_edd
    init_cost = cost_edd_ig
    init_rule = "EDD"

print(f"\n[IG 초기해] 기준 규칙 = {init_rule}, Total Tardiness = {init_cost}")

def destruction(sequence, d_remove, rng):
    seq = sequence[:]
    removed = []
    for _ in range(d_remove):
        idx = rng.randrange(len(seq))
        removed.append(seq.pop(idx))
    return removed, seq

def greedy_insert_one(partial, job, p, d):
    best_seq = None
    best_cost = float("inf")
    for pos in range(len(partial) + 1):
        new_seq = partial[:pos] + [job] + partial[pos:]
        cost = total_tardiness(new_seq, p, d)
        if cost < best_cost:
            best_cost = cost
            best_seq = new_seq
    return best_seq

def construction(partial_sequence, removed_jobs, p, d):
    seq = partial_sequence[:]
    for job in removed_jobs:
        seq = greedy_insert_one(seq, job, p, d)
    return seq

def iterated_greedy(p, d, init_seq,
                    d_min=2,           # 제거 개수 최소
                    d_max=6,           # 제거 개수 최대
                    max_time=TIME_LIMIT_LS,
                    max_iter=None,
                    seed=0,
                    log_interval=60.0):
    rng = random.Random
    m(seed)

    current = init_seq[:]
    current_cost = total_tardiness(current, p, d)

    best = current[:]
    best_cost = current_cost

    start = time.time()
    it = 0

    log = [(0.0, best_cost)]
    last_print = 0.0

    while True:
        it += 1
        now = time.time()
        if max_iter is not None and it > max_iter:
            break
        if max_time is not None and (now - start) >= max_time:
            break

        # 🔥 여기서 매 iteration마다 랜덤하게 d_remove 선택
        d_remove = rng.randint(d_min, d_max)

        removed, partial = destruction(current, d_remove, rng)
        new_seq = construction(partial, removed, p, d)
        new_cost = total_tardiness(new_seq, p, d)

        current = new_seq
        current_cost = new_cost

        if new_cost < best_cost:
            best = new_seq[:]
            best_cost = new_cost
            elapsed = now - start
            log.append((elapsed, best_cost))
            if elapsed - last_print >= log_interval or len(log) == 2:
                print(f"[IG] {elapsed:.2f} sec, best = {best_cost} (d_remove={d_remove})")
                last_print = elapsed

    return best, best_cost, log


print("\n=== Iterated Greedy (time-limited) ===")
best_seq_ig, best_cost_ig, ig_log = iterated_greedy(
    p, d,
    init_seq=init_seq,
    d_min=2,
    d_max=6,
    max_time=TIME_LIMIT_LS,
    max_iter=None,
    seed=42,
    log_interval=60.0
)

print("=== IG 결과 ===")
print("Best total tardiness:", best_cost_ig)


# =====================================================
# 7. Simulated Annealing (SA)
# =====================================================
def random_neighbor(order,
                    p_swap=0.4,
                    p_insert=0.4,
                    p_block=0.2,
                    max_block_len=10):
    n = len(order)
    new_order = order[:]
    r = random.random()

    if r < p_swap:
        i, j = random.sample(range(n), 2)
        new_order = swap(new_order, i, j)
        op_type = "swap"
    elif r < p_swap + p_insert:
        i, j = random.sample(range(n), 2)
        new_order = insert(new_order, i, j)
        op_type = "insert"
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

def simulated_annealing(
    init_order,
    p, d,
    T0=500.0,
    Tmin=1e-3,
    alpha=0.995,
    time_limit_sec=TIME_LIMIT_LS,
    log_interval=60.0
):
    start_time = time.time()

    current_order = init_order[:]
    current_cost = total_tardiness(current_order, p, d)

    best_order = current_order[:]
    best_cost = current_cost

    T = T0
    iter_cnt = 0

    sa_log = [(0.0, best_cost)]
    last_print = 0.0

    while (time.time() - start_time) < time_limit_sec:
        iter_cnt += 1

        neighbor_order, op_type = random_neighbor(current_order)
        neighbor_cost = total_tardiness(neighbor_order, p, d)

        delta = neighbor_cost - current_cost

        if delta <= 0:
            current_order = neighbor_order
            current_cost = neighbor_cost
        else:
            prob = math.exp(-delta / (T if T > 1e-9 else 1e-9))
            if random.random() < prob:
                current_order = neighbor_order
                current_cost = neighbor_cost

        if current_cost < best_cost:
            best_order = current_order[:]
            best_cost = current_cost
            elapsed = time.time() - start_time
            sa_log.append((elapsed, best_cost))
            if elapsed - last_print >= log_interval or len(sa_log) == 2:
                print(f"[SA] {elapsed:.2f} sec, best = {best_cost}")
                last_print = elapsed

        if iter_cnt % job_num == 0:
            T *= alpha

    elapsed_total = time.time() - start_time
    return best_order, best_cost, elapsed_total, iter_cnt, sa_log

print("\n=== Simulated Annealing (랜덤 연산자: swap / insert / block_reverse) ===")
sa_init_order = base_order[:]  # SPT/EDD 중 더 좋은 쪽

sa_best_order, sa_best_tt, sa_elapsed, sa_iter, sa_log = simulated_annealing(
    sa_init_order,
    p, d,
    T0=500.0,
    Tmin=1e-3,
    alpha=0.995,
    time_limit_sec=TIME_LIMIT_LS,
    log_interval=60.0,
)
print(f"[SA] Tardiness = {sa_best_tt}, Time = {sa_elapsed:.2f} 초, Iter = {sa_iter}회")


# =====================================================
# 8. 최종 요약 출력
# =====================================================
print("\n================ Summary (Same 100-Job Instance) ================")
if gurobi_tt is not None:
    print(f"Gurobi          : Tardiness = {gurobi_tt:.2f},  Time = {elapsed_gurobi:.2f} 초, Status = {m.status}")
else:
    print("Gurobi          : 해를 찾지 못함")

print(f"SPT Heuristic   : Tardiness = {spt_tt},    Time = {elapsed_spt:.4f} 초")
print(f"EDD Heuristic   : Tardiness = {edd_tt},    Time = {elapsed_edd:.4f} 초")

print(f"[TL Swap LS]    : Tardiness = {tls_swap_tt},   Time = {tls_swap_elapsed:.2f} 초, 반복 = {tls_swap_iter}회")
print(f"[TL Insert LS]  : Tardiness = {tls_insert_tt}, Time = {tls_insert_elapsed:.2f} 초, 반복 = {tls_insert_iter}회")
print(f"[TL Block LS]   : Tardiness = {tls_block_tt},  Time = {tls_block_elapsed:.2f} 초, 반복 = {tls_block_iter}회")

print(f"[Iterated Greedy] Tardiness = {best_cost_ig}")
print(f"[SA]             Tardiness = {sa_best_tt}, Time = {sa_elapsed:.2f} 초, Iter = {sa_iter}회")
print("===============================================================")


# =====================================================
# 9. 시각화: 시간 대비 Total Tardiness 변화
# =====================================================
# 전체 시간 스케일
max_time = 0.0
all_logs = [gurobi_log, swap_log, insert_log, block_log, ig_log, sa_log]
for log in all_logs:
    if log:
        max_time = max(max_time, log[-1][0])
if max_time == 0.0:
    max_time = TIME_LIMIT_LS

# SPT/EDD는 시간 0에서 고정값 → 그래프에서 가로선이 되도록 끝까지 연장
def extend_constant_log(cost, total_time):
    return [(0.0, cost), (total_time, cost)]

spt_log_ext = extend_constant_log(spt_tt, max_time)
edd_log_ext = extend_constant_log(edd_tt, max_time)

# Gurobi/LS/IG/SA도 마지막 값을 끝까지 이어서 보기 좋게
def extend_log_to_end(log, total_time):
    if not log:
        return []
    if log[-1][0] < total_time:
        return log + [(total_time, log[-1][1])]
    return log

gurobi_log_ext = extend_log_to_end(gurobi_log, max_time)
swap_log_ext   = extend_log_to_end(swap_log, max_time)
insert_log_ext = extend_log_to_end(insert_log, max_time)
block_log_ext  = extend_log_to_end(block_log, max_time)
ig_log_ext     = extend_log_to_end(ig_log, max_time)
sa_log_ext     = extend_log_to_end(sa_log, max_time)

plt.figure(figsize=(10, 6))

def plot_log(log, label):
    if not log:
        return
    times = [t for t, _ in log]
    costs = [c for _, c in log]
    plt.step(times, costs, where="post", label=label)

plot_log(gurobi_log_ext, "Gurobi")
plot_log(spt_log_ext, "SPT")
plot_log(edd_log_ext, "EDD")
plot_log(swap_log_ext, "Swap LS")
plot_log(insert_log_ext, "Insert LS")
plot_log(block_log_ext, "Block LS")
plot_log(ig_log_ext, "Iterated Greedy")
plot_log(sa_log_ext, "Simulated Annealing")

plt.xlabel("Time (sec)")
plt.ylabel("Total Tardiness")
plt.title("Total Tardiness vs Time (100-Job Single Machine Instance)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
