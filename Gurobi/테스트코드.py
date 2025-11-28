import gurobipy as gp
from gurobipy import GRB

# 새 모델 생성
m = gp.Model("test")

# 변수 추가 (binary 변수)
x = m.addVar(vtype=GRB.BINARY, name="x")
y = m.addVar(vtype=GRB.BINARY, name="y")

# 목적함수: maximize x + y
m.setObjective(x + y, GRB.MAXIMIZE)

# 제약식: x + 2y <= 2
m.addConstr(x + 2 * y <= 2, "c0")

# 최적화 실행
m.optimize()

# 결과 출력
for v in m.getVars():
    print(f"{v.varName} = {v.x}")

print(f"Optimal Objective Value: {m.objVal}")
