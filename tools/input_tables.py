import numpy as np
from numpy.polynomial import legendre as L, polynomial as P
from scipy.special import i0
K=8; DEG=11; edge=20.0/96.0
atten=min(2.285*(2*np.pi*(1-2*edge))*(2*K)+8.0,200.0)
beta=0.1102*(atten-8.7) if atten>50 else 0.5842*max(atten-21,0)**0.4+0.07886*max(atten-21,0)
def h(x):
    r=x/K
    if abs(r)>=1: return 0.0
    win=i0(beta*np.sqrt(1-r*r))/i0(beta)
    return (1.0 if abs(x)<1e-12 else np.sin(np.pi*x)/(np.pi*x))*win
xs,ws=np.polynomial.legendre.leggauss(32)
B=np.zeros((2*K,DEG+1))
for ji in range(2*K):
    j=ji-(K-1)
    for x,w in zip(xs,ws):
        tau=0.5*(x+1); hv=h(tau-j)
        for d in range(DEG+1):
            c=np.zeros(d+1); c[d]=1
            B[ji,d]+=(2*d+1)*0.5*w*hv*L.legval(x,c)
# M: Legendre coefficients c_p of the rate on the tick (x = 2 tau - 1) -> monomial coefficients in v = tau - 1/2
# of the phase E(tau) = integral_0^tau, Legendre-truncated at degree 7
M=np.zeros((8,DEG+1))
for p in range(DEG+1):
    c=np.zeros(p+1); c[p]=1
    integ=L.legint(c, lbnd=-1)*0.5          # d tau = dx / 2
    integ=integ[:8] if len(integ)>8 else np.pad(integ,(0,8-len(integ)))
    mono_x=L.leg2poly(integ)                 # powers of x
    mono_x=np.pad(mono_x,(0,8-len(mono_x)))
    M[:,p]=[mono_x[k]*2.0**k for k in range(8)]   # x = 2 v
def arr(name,a,doc):
    flat=a.flatten()
    return "%s\npub const %s: [f64; %d] = [\n%s\n]\n"%(doc,name,len(flat),"\n".join("    "+", ".join(repr(float(v)) for v in flat[i:i+4])+"," for i in range(0,len(flat),4)))
open('/tmp/gen/tables.txt','w').write(arr('IN_B',B,"/// `IN_B[j * 12 + p]`: the Legendre coefficients, on one tick, of the kernel piece that sample j of\n/// the sixteen kept (oldest first) contributes. A Kaiser-windowed sinc of half-width eight ticks\n/// for a signal that ends at 20 kHz of a 96 kHz tick rate.")+"\n"+arr('IN_M',M,"/// `IN_M[k * 12 + p]`: what Legendre coefficient p of a rate on the tick adds to coefficient k of\n/// its integral from the tick's start, as a polynomial in the place measured from the tick's\n/// middle; the integral is cut at its eighth Legendre term first."))
print(atten,beta,B.shape,M.shape)
# check: reconstruct a 15 kHz sine at 96 kHz
n=np.arange(64); f=15000/96000; x=np.sin(2*np.pi*f*n+0.3)
m=30; hist=x[m-K+1:m+K+1]; c=hist@B
taus=np.linspace(0,1,9); rec=[L.legval(2*t-1,c) for t in taus]; true=np.sin(2*np.pi*f*(m+taus)+0.3)
print('reconstruction error at 15 kHz', np.abs(np.array(rec)-true).max())
# check M: phase from rate
E=M@c; v=taus-0.5; Ev=sum(E[k]*v**k for k in range(8)); true_E=(-np.cos(2*np.pi*f*(m+taus)+0.3)+np.cos(2*np.pi*f*m+0.3))/(2*np.pi*f)
print('phase error', np.abs(Ev-true_E).max())
