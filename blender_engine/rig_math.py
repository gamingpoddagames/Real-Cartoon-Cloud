"""Renderer-independent motion primitives, in metres and seconds."""
from math import sin, pi, sqrt
def smooth(u):
    u=max(0.,min(1.,u))
    return u*u*u*(10+u*(-15+6*u))
def foot_target(t, period=1.2, stride=.65, phase=0., stance=.65, lift=.12):
    """World-space foot trajectory; stance is stationary."""
    q=t/period+phase
    n=int(q//1)
    u=q-n
    x=n*stride
    if u<=stance:
        return x,0.
    v=(u-stance)/(1-stance)
    return x+stride*smooth(v),lift*sin(pi*v)**2
def knee_2d(hip, ankle, upper, lower, bend=1):
    dx,dy=ankle[0]-hip[0],ankle[1]-hip[1]
    d=sqrt(dx*dx+dy*dy)
    if not abs(upper-lower)<d<upper+lower:
        raise ValueError("Unreachable leg target")
    a=(upper*upper-lower*lower+d*d)/(2*d)
    h=sqrt(max(0.,upper*upper-a*a))*bend
    return hip[0]+(a*dx-h*dy)/d,hip[1]+(a*dy+h*dx)/d
