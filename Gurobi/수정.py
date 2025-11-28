from gurobipy import *
import random

# =======================
# 파라미터 (변수로 관리)
# =======================
job_num         = 100     # range(100) (x) -> range(job_num) (o)
seed            = 42
pt_min, pt_max  = 1, 20   # 처리시간 p 범위
due_tightness   = 0.6     # (0.4~0.8 권장) 전체 공정합의 일부 구간에서 due 생성
TIME_LIMIT_SEC  = 1800    # 30분 제한
# =======================

random.seed(seed)

# --- 잡/데이터 생성 ---
jobs = [f"J{idx:03d}" for idx in range(1, job_num+1)]
p = {j: random.randint(pt_min, pt_max) for j in jobs}
sum_p = sum(p.values())

# due를 너무 크지도/작지도 않게: [0.3*h, 0.7*h]에서 균등, 단 d>=p[j] 보장
h = int(due_tightness * sum_p)
due_min = int(0.3 * h)
due_max = max(due_min + pt_max, int(0.7 * h))
d = {j: max(p[j], random.randint(due_min, due_max)) for j in jobs}

# # 모델 생성
# m = Model("Single_Machine_Tardiness")
# m.Params.TimeLimit = TIME_LIMIT_SEC
# # 필요시 갭 제한: m.Params.MIPGap = 0.01

# # 변수 생성 (네 코드 유지)
# y = m.addVars(jobs, jobs, vtype=GRB.BINARY, name="y")   # i가 j보다 먼저면 1
# for j in jobs:
#     y[j, j].ub = 0  # 자기 자신 금지

# C = m.addVars(jobs, vtype=GRB.CONTINUOUS, name="C")     # 완료시간
# T = m.addVars(jobs, vtype=GRB.CONTINUOUS, name="T")     # 지연시간

# # 목적 함수
# m.setObjective(quicksum(T[j] for j in jobs), GRB.MINIMIZE)

# # 제약조건
# # 1) 완료시간 (원 코드 유지: 선행 수의 누적 p로 C를 정의) - 유휴시간 허용 X 모델
# for j in jobs:
#     m.addConstr(C[j] == p[j] + quicksum(p[i] * y[i, j] for i in jobs if i != j))

# # 2) 쌍별 순서(one must precede the other)
# for i in jobs:
#     for j in jobs:
#         if i != j:
#             m.addConstr(y[i, j] + y[j, i] == 1)

# # 3) (변경) 순환방지 대신 Big-M 비겹침 제약
# #    i가 j보다 먼저면 C[i] <= C[j] - p[j]
# #    j가 i보다 먼저면 C[j] <= C[i] - p[i]
# #    이를 Big-M으로 선형화:
# #    C[i] <= C[j] - p[j] + M*(1 - y[i,j])
# #    C[j] <= C[i] - p[i] + M*(y[i,j])
# M = sum_p
# for i in jobs:
#     for j in jobs:
#         if i == j:
#             continue
#         m.addConstr(C[i] <= C[j] - p[j] + M * (1 - y[i, j]), name=f"nonoverlap1[{i},{j}]")
#         m.addConstr(C[j] <= C[i] - p[i] + M * (y[i, j]),     name=f"nonoverlap2[{i},{j}]")

# # 4) Tardiness 정의
# for j in jobs:
#     m.addConstr(T[j] >= C[j] - d[j])
#     m.addConstr(T[j] >= 0)

# # 최적화 실행
# m.optimize()

# # 결과 출력
# if m.status in [GRB.OPTIMAL, GRB.TIME_LIMIT, GRB.SUBOPTIMAL]:
#     if m.status == GRB.OPTIMAL:
#         print("최적해를 찾았습니다.")
#     else:
#         print("시간 제한 내 최선해(또는 부분 최적해)를 찾았습니다.")
#     print("목적함수 값 (총 Tardiness):", m.ObjVal)

#     # 변수값 출력(많으니 필요하면 주석 해제)
#     # print("\n=== 변수값 ===")
#     # for v in m.getVars():
#     #     print(f"{v.VarName} = {v.X:.2f}")

#     # 작업 순서 (완료시간 기준)
#     print("\n=== Optimal Job Order ===")
#     print(" → ".join(sorted(jobs, key=lambda j: C[j].X)))
# else:
#     print("❌ 최적해를 찾지 못했거나 문제가 발생했습니다.")


# =========================
# 🔹 SPT / EDD 비교 (동일 데이터셋)
# =========================
def total_tardiness(order):
    time, total = 0, 0
    for j in order:
        time += p[j]
        tardiness = max(0, time - d[j])
        total += tardiness
    return total

# --- 규칙 기반 정렬 ---
spt_order = sorted(jobs, key=lambda j: p[j])
edd_order = sorted(jobs, key=lambda j: d[j])

# --- 각 규칙의 총 Tardiness 계산 ---
spt_tt = total_tardiness(spt_order)
edd_tt = total_tardiness(edd_order)

print("\n==============================")
print("📊 Heuristic vs Optimization 비교")
print("==============================")
print(f"SPT 순서: {' → '.join(spt_order)} | 총 Tardiness = {spt_tt}")
print(f"EDD 순서: {' → '.join(edd_order)} | 총 Tardiness = {edd_tt}")
print("==============================\n")
