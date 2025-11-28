from gurobipy import *

# 모델 생성
m = Model()

# 변수 생성
x = m.addVar(vtype=GRB.BINARY, name="x")
y = m.addVar(vtype=GRB.BINARY, name="y")
z = m.addVar(vtype=GRB.BINARY, name="z")

# vars = m.addVars(["x","y","z"], vtype=GRB.BINARY, name="")
# 처음 작성코드
# x = m.addVars(3, vtype=GRB.BINARY, name="x") 
# ->같은 성격의 변수 여러 개를 한꺼번에 만들고 싶을 때”
# ex) 시간, 도시 등 인덱스로 구분되는 변수 사용하는 반복구조 있는 문제
# Q. 10개의 시간대별 생산 여부 (x[0] = 1 이면 0번째 시간대 생산)
# Q. 5개 도시 방문 여부 (x[2] = 1 이면 2번 도시 방문)
# 예제1과 같은 이름이 다 다른 변수가 필요할땐 addVar 여러번 쓰거나 addVars["x", "y", "z"]의 형태로

# 제약 조건 
m.addConstr(x + 2*y + 3*z <= 4, "c0") 
m.addConstr(x + y >= 1, "c1")

# 목적 함수
m.setObjective(x + y+ 2*z, GRB.MAXIMIZE)

# 최적화
m.optimize()

# 결과 출력
# m.ObjVal : 최적 목적함수 값 저장
# m.getVars() : 모델에 포함된 모든 변수 객체 리스트 반환
# v.VarName : 변수 이름 (x, y, z)
# v.X : 최적해에서 해당 변수의 값
if m.status == GRB.OPTIMAL:
    print("최적해를 찾았습니다.")
    print("목적함수: ", m.ObjVal)
    for v in m.getVars():
        print(f"{v.VarName} = {v.X}")
else:
    print("최적해를 찾지 못했거나 문제가 발생했습니다.")