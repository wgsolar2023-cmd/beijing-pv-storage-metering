import ctypes as ct, numpy as np,pandas as pd
from itertools import product
from functools import lru_cache
from scipy.optimize import brentq
df=pd.read_csv('inputs25.csv.gz',parse_dates=True,index_col=0)
L={k:np.ascontiguousarray(df[k].values) for k in df};F=L.pop('f')
cuts=np.r_[0,df.groupby(df.index.year).size().cumsum()].astype('int32')
assert cuts[-1]==219168 and len(cuts)==26
fun=ct.CDLL('./flow.so').calc
ar=np.ctypeslib.ndpointer(dtype='float64',flags='C_CONTIGUOUS')
fun.argtypes=[ar,ar,np.ctypeslib.ndpointer(dtype='int32'),ar,ct.c_double,ct.c_int,ct.c_int,ct.c_double,ct.c_double];fun.restype=None
@lru_cache(maxsize=35000)
def sim(name,P,k=1,life=15,fade=.01,factor=1.):
 out=np.zeros((25,6))
 fun(L[name],F,cuts,out,P,k,life,fade,factor)
 assert np.max(abs(out[:,4]*.9-out[:,3]*np.sqrt(.9)-out[:,1]))<1e-6
 assert np.max(out[:,5]-.9*257*k*(1-fade*(np.arange(25)%life)))<1e-6
 return out
def factors(r,life,salvage=0):
 w=(1+r)**(-np.arange(1.,26.))
 R=sum((1+r)**(-z) for z in range(0,25,life))-salvage*((-25)%life)/life*w[-1]
 return w,R
def values(name,P,k=1,life=15,fade=.01,rate=.08,price=.4883,cost=640,factor=1.,salvage=0):
 out=sim(name,P,k,life,fade,factor)
 w,R=factors(rate,life,salvage)
 gain=price*(out[:,1]@w)-257*k*(cost*R+10*w.sum())
 base=price*(out[:,0]@w)-P*(2700+46*w.sum())
 return gain,base+gain,(price*(out[:,1]@w)/(257*max(k,1))-10*w.sum())/R
def critical(name,**kw):
 def calc(p):return values(name,p,**kw)[0]
 pts=np.r_[np.arange(0,1501,10)]
 a=np.array([calc(float(p)) for p in pts]);ii=np.flatnonzero(np.diff(np.sign(a)))
 return [brentq(calc,pts[j],pts[j+1]) for j in ii]
