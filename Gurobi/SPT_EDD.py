# 고정 데이터셋 (과제 3,4와 동일)
jobs = [
    {"id": "A", "p": 3, "d": 4},
    {"id": "B", "p": 4, "d": 6},
    {"id": "C", "p": 2, "d": 7},
    {"id": "D", "p": 5, "d": 10}
]

def total_tardiness(order):
    time, total = 0, 0
    for j in order:
        time += j["p"]
        tardiness = max(0, time - j["d"])
        total += tardiness
        print(f"Job {j['id']} -> 완료시간={time}, 납기={j['d']}, T={tardiness}")
    return total

# EDD
def get_d(jobs):
    return jobs["d"]

edd_order = sorted(jobs, key=get_d)
print("\n=== EDD ===")
EDD_total = total_tardiness(edd_order)
print("EDD 순서:", [j["id"] for j in edd_order], "총 Tardiness =", EDD_total)

# SPT
def get_p(jobs):
    return jobs["p"] 
    
spt_order = sorted(jobs, key=get_p)
print("\n=== SPT ===")
SPT_total = total_tardiness(spt_order)
print("SPT 순서:", [j["id"] for j in spt_order], "총 Tardiness =", SPT_total)
