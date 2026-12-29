import sys, time, math

class State:
    def __init__(self,x,y,z):
        self.x,self.y,self.z=x,y,z
    def step(self, request):
        if (self.z > 0):
            self.z = (self.z - 1)
        else:
            if (self.x == self.y):
                self.y = request
                self.z = 3
            else:
                if (self.x < self.y):
                    self.x = (self.x + 1)
                else:
                    self.x = (self.x - 1)
        return ((self.x * 7) + self.z)

def kernel(seed):
    a = State(0, 0, 0)
    b = State(32, 32, 0)
    s = 0
    for i in range(0, 700000):
        s = ((s + a.step(((i * seed) % 37))) + b.step(((i + seed) % 37)))
    return float(s)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
