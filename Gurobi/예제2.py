from gurobipy import *

# 모델 생성
m = Model()

# 변수 생성
x = m.addVar()
y = m.addVar()

# 제약 조건
m.addConstr(x - y <=4, "c0")
m.addConstr(x + y <= 4, "c1")
m.addConstr(-0.25*x + y <= 1, "c2")

# 목적 함수
m.setObjective(y, GRB.MAXIMIZE)

# 최적화
m.optimize()

# 결과
if m.status == GRB.OPTIMAL:
    print("최적해를 찾았습니다.")
    print("목적함수: ", m.ObjVal)
    print("x =", x.X)
    print("y =", y.X)
else:
    print("최적해를 찾지 못했거나 문제가 발생했습니다.")
