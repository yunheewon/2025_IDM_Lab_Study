import time
import random

# 고정 문제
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

# id -> p, d 로 변환 
p = {jid: proc for (jid, proc, due) in jobs_data}
d = {jid: due  for (jid, proc, due) in jobs_data}

def total_tardiness(sequence, p, d):
    # 주어진 순서(sequence)에 대한 총 Tardiness 계산
    t = 0          # completion time
    total_T = 0
    for j in sequence:
        t += p[j]
        Tj = max(0, t - d[j])
        total_T += Tj
    return total_T

def initial_solution(jobs_data, rule="EDD"):
    # rule: 'SPT' or 'EDD
    if rule == "SPT":
        # 처리시간 짧은 순
        seq = sorted(jobs_data, key=lambda x: (x[1], x[0]))
    else:  # EDD
        # 납기 순
        seq = sorted(jobs_data, key=lambda x: (x[2], x[0]))
    return [jid for (jid, _, _) in seq]

# 둘 다 만들어 보고 더 좋은 쪽 선택
init_spt = initial_solution(jobs_data, "SPT")
init_edd = initial_solution(jobs_data, "EDD")

cost_spt = total_tardiness(init_spt, p, d)
cost_edd = total_tardiness(init_edd, p, d)

if cost_spt <= cost_edd:
    init_seq = init_spt
    init_cost = cost_spt
    init_rule = "SPT"
else:
    init_seq = init_edd
    init_cost = cost_edd
    init_rule = "EDD"

print(f"[초기해] 기준 규칙 = {init_rule}, Total Tardiness = {init_cost}")

def destruction(sequence, d_remove, rng):

    #현재 순서에서 d_remove개의 job을 '순서 있게' 랜덤하게 뽑아서 제거
    #반환: removed_jobs(list), partial_sequence(list)
    
    seq = sequence[:]  
    removed = []

    for _ in range(d_remove):
        idx = rng.randrange(len(seq))  # 0 ~ len(seq)-1
        removed.append(seq.pop(idx))

    # removed 순서 = 뽑힌 순서
    return removed, seq


def greedy_insert_one(partial, job, p, d):
    # partial 시퀀스에 job 하나를 넣을 때, 가능한 모든 위치를 다 넣어보고
    # 가장 tardiness가 작은 시퀀스를 골라서 돌려주는 함수 

    # 시퀀스에 job을 넣을 위치를 0~len(partial)까지 모두 시험해보고
    # total tardiness가 최소가 되는 위치에 삽입
    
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
    # destruction에서 빠진 job들을 하나씩 greedy하게 다시 삽입
    # greedy_insert_one은 “job 1개”를 잘 넣는 함수
    # construction은 그걸 여러 번 호출해서 removed_jobs 전체를 처리하는 함수
    seq = partial_sequence[:]
    for job in removed_jobs:
        seq = greedy_insert_one(seq, job, p, d) 
    return seq

# 위의 과정들을 계속 반복하는 함수
def iterated_greedy(p, d, init_seq, 
                    d_remove=3,
                    max_time=1800,   # 초 단위, 1800이면 30분
                    max_iter=None,
                    seed=0):
    """
    Iterated Greedy 알고리즘 (싱글 머신 total tardiness 최소화)
    - p, d : dict (job_id -> p_j, d_j)
    - init_seq : 초기 순열(list of job_id)
    - d_remove : destruction에서 제거할 job 개수
    - max_time : 시간 제한(초)
    - max_iter : 반복 횟수 제한, none -> 시간제한으로
    """
    rng = random.Random(seed)

    current = init_seq[:]
    current_cost = total_tardiness(current, p, d)

    best = current[:]
    best_cost = current_cost

    start = time.time()
    it = 0

    while True:
        it += 1
        # 종료 조건 체크
        if max_iter is not None and it > max_iter:
            break
        if max_time is not None and (time.time() - start) >= max_time:
            break

        # DESTRUCTION 
        removed, partial = destruction(current, d_remove, rng)

        # CONSTRUCTION 
        new_seq = construction(partial, removed, p, d)
        new_cost = total_tardiness(new_seq, p, d)

        # acceptance rule: 새 해로 이동 (좋든 나쁘든) + best는 따로 기억
        current = new_seq
        current_cost = new_cost

        if new_cost < best_cost:
            best = new_seq[:]
            best_cost = new_cost

    return best, best_cost

best_seq_ig, best_cost_ig = iterated_greedy(
    p, d,
    init_seq=init_seq,
    d_remove=3,        # 3개
    max_time=1800,     # 30분
    max_iter=None,
    seed=42
)

print("=== IG 결과 ===")
print("Best total tardiness:", best_cost_ig)
print("Best sequence (job ids):", best_seq_ig)
