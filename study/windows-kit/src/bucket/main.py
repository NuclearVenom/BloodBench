import sys, time, math

class State:
    def __init__(self,x,y,z):
        self.x,self.y,self.z=x,y,z
    def step(self, qty):
        self.x = (self.x + self.y)
        if (self.x > self.z):
            self.x = self.z
        if (qty > self.x):
            return 0
        self.x = (self.x - qty)
        return qty

def kernel(seed):
    first = State(0, 13, 120)
    second = State(0, 11, 79)
    s = 0
    for i in range(0, 800000):
        v = first.step(((i * seed) % 41))
        s = ((s + second.step(v)) + second.x)
    return float(s)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
