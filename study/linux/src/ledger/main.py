import sys, time, math

class State:
    def __init__(self,x,y,z):
        self.x,self.y,self.z=x,y,z
    def step(self, amount):
        if ((self.x + amount) >= 0):
            self.x = (self.x + amount)
            self.y = (self.y + 1)
            return amount
        self.z = (self.z + 1)
        return 0

def kernel(seed):
    a = State(1000, 0, 0)
    b = State(1000, 0, 0)
    s = 0
    for i in range(0, 450000):
        paid = a.step((-((i * seed) % 97)))
        b.step((-paid))
        back = b.step((-((i + seed) % 89)))
        a.step((-back))
        s = ((s + a.x) + (3 * b.x))
    return float(((((s + (a.z * 7)) + b.z) + a.y) + b.y))

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
