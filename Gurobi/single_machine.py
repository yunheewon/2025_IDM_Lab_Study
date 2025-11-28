from gurobipy import *

# 예시데이터 (4개의 job)
jobs = ["A", "B", "C", "D"]
p = {"A": 3, "B": 4, "C": 2, "D": 5}   # 처리시간
d = {"A": 4, "B": 6, "C": 7, "D": 10}  # 납기시간

# 모델 생성
m = Model("Single_Machine_Tardiness")

# 변수 생성
y = m.addVars(jobs, jobs, vtype=GRB.BINARY, name="y") 
# m.addVars(jobs, jobs, ...) -> jobs x jobs 로 모든 쌍(i, j)에 대해 이진변수 yij 만듦
# job i 가 job j 보다 먼저 수행되면 y=1

C = m.addVars(jobs, vtype=GRB.CONTINUOUS, name="C") #완료시간
T = m.addVars(jobs, vtype=GRB.CONTINUOUS, name="T") #지연시간
# jobs 집합을 인덱스로 해서 각 작업 j의 변수 생성

# 목적 함수
m.setObjective(quicksum(T[j] for j in jobs), GRB.MINIMIZE)

# 제약조건
# 1. 완료 시간 
for j in jobs:
    m.addConstr(C[j] == p[j] + quicksum(p[i] * y[i, j] for i in jobs if i != j))

# 2. 작업별 쌍 순서
for i in jobs:
    for j in jobs:
        if i != j:
            m.addConstr(y[i,j] + y[j,i] == 1)

# 3. 순환 방지
for i in jobs:
    for j in jobs:
        for k in jobs:
            if i != j and j != k and k != i :
                m.addConstr(y[i, j] + y[j, k] + y[k, i] <= 2)

# 4. Tardiness 정의
for j in jobs:
    m.addConstr(T[j] >= C[j] - d[j])
    m.addConstr(T[j] >= 0)

# 최적화 실행
m.optimize()

# 결과 출력
if m.status == GRB.OPTIMAL:
    print("최적해를 찾았습니다.")
    print("목적함수 값 (총 Tardiness):", m.ObjVal)

    # 변수값 출력
    print("\n=== 변수값 ===")
    for v in m.getVars():
        print(f"{v.VarName} = {v.X:.2f}")

    # 작업 순서 (완료시간 기준)
    print("\n=== Optimal Job Order ===")
    print(" → ".join(sorted(jobs, key=lambda j: C[j].X)))

else:
    print("❌ 최적해를 찾지 못했거나 문제가 발생했습니다.")


import matplotlib.pyplot as plt

# 작업 순서 (완료시간 기준으로 정렬)
order = sorted(jobs, key=lambda j: C[j].X)

# 각 job의 시작시간 & 완료시간 계산
schedule = []
for j in order:
    finish = C[j].X
    start = finish - p[j]   # 완료시간 - 처리시간 = 시작시간
    schedule.append((j, start, finish))

# 간트 차트 그리기
fig, ax = plt.subplots(figsize=(8,4))
for job, start, finish in schedule:
    ax.barh(y=job, width=finish-start, left=start, height=0.4, align='center')
    ax.text((start+finish)/2, job, f"{job}", va='center', ha='center', color="white", fontsize=12)

# 축 설정
ax.set_xlabel("시간")
ax.set_ylabel("작업(Job)")
ax.set_title("Optimal Job Schedule (Gantt Chart)")
plt.show()
