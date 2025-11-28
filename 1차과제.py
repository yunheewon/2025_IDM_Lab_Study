# Job 랜덤 생성
import random

random.seed(1)  # 똑같은 랜덤 값 나오도록 고정

#job 12개 생성 
# 빈 리스트 생성 후 작업시간, 납기일 랜덤으로 반복 생성하여 리스트 추가
job = []
for i in range(12):
    job_id = i + 1
    p = random.randint(1, 10) # p = processing_time : 1~15분 랜덤
    d = random.randint(2, 50) # d = due_date : 2~50분 랜덤
    job.append({"id": job_id, "p": p, "d": d})


#for j in job:
#    print(j)

# EDD 로직 구현 : d 가 작은 것 부터
# job에서 d만 추출 
def get_d(job):
    return job["d"]  # 리스트 중 딕셔너리(job) 하나만 받아 d를 반환

edd_order = sorted(job, key=get_d) 

print("[EDD_order]")  # d가 짧은 순서대로 리스트 정렬
for i in edd_order:
    print(i)


#SPT 로직 구현 : p가 작은 것 부터
#job에서 p만 추출
def get_p(job):
    return job["p"] 

spt_order = sorted(job, key=get_p)

print("[SPT_order]") #p가 짧은 순서대로 리스트 정렬
for i in spt_order:
    print(i)


# Total_Tardiness 계산
#EDD
time = 0  #작업 시간
EDD_total_tardiness = 0 
SPT_total_tardiness = 0

for j in edd_order: 
    time += j["p"] #누적 작업 시간
    tardiness = max(0, time - j["d"]) #납기일보다 빠르면 음수이므로 -> 0으로 처리
    EDD_total_tardiness += tardiness 
    print(f"Job {j['id']} -> 총작업진행시간={time}, d={j['d']}, T={tardiness}")

print("EDD_Total Tardiness =", EDD_total_tardiness)

#SPT
time = 0
SPT_total_tardiness = 0

for j in spt_order: 
    time += j["p"] #누적 작업 시간
    tardiness = max(0, time - j["d"]) #납기일보다 빠르면 음수이므로 -> 0으로 처리
    SPT_total_tardiness += tardiness 
    print(f"Job {j['id']} -> 총작업진행시간={time}, d={j['d']}, T={tardiness}")

print("SPT_Total Tardiness =", SPT_total_tardiness)

