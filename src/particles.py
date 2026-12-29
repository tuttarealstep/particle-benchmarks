import time
COUNTS = [1000, 10000, 50000, 250000, 1000000]
def init(n):
    p=[0.0]*(n*4)
    for i in range(n):
        k=i*4
        p[k]=float((i*17)%1024)
        p[k+1]=float((i*31)%768)
        p[k+2]=(i%29-14)*.25
        p[k+3]=(i%23-11)*.25
    return p
def step(p,n):
    for i in range(n):
        k=i*4
        x,y,vx,vy=p[k],p[k+1],p[k+2],p[k+3]
        vy+=.125
        x+=vx
        y+=vy
        if x<0:
            x=-x
            vx=-vx
        elif x>1024:
            x=2048-x
            vx=-vx
        if y<0:
            y=-y
            vy=-vy
        elif y>768:
            y=1536-y
            vy=-vy
        p[k],p[k+1],p[k+2],p[k+3]=x,y,vx,vy
def checksum(p):
    return sum(v*((i%4)+1) for i,v in enumerate(p))
if __name__=="__main__":
    for n in COUNTS:
        steps=max(2,2000000//n)
        warm=init(n)
        for _ in range(steps):step(warm,n)
        del warm
        for r in range(5):
            p=init(n)
            t=time.perf_counter_ns()
            for _ in range(steps):step(p,n)
            ns=time.perf_counter_ns()-t
            print(n,steps,r,ns,checksum(p),sep=',',flush=True)
