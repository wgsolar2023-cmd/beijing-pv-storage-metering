from model import *
from scipy.optimize import linprog
from scipy.sparse import diags,eye,hstack
rows=[]
for name,p,ks in [('A',369.36,[1,3]),('B',369.36,[1,2]),('C',369.36,[1]),('C',1231.2,[1,3]),('A',215.46,[1])]:
 for k,y in product(ks,[0,14,15,24]):
  sl=slice(cuts[y],cuts[y+1]);l=L[name][sl];f=p*np.minimum(.99*.996**y*F[sl],1/1.2)
  n=len(l);e=np.sqrt(.9);U=.9*k*257*(1-.01*(y%15));w=k*125.
  mat=hstack([-e*eye(n),eye(n)/e,diags([np.ones(n),-np.ones(n-1)],[0,-1])],format='csr')
  bnd=np.r_[np.minimum(np.maximum(f-l,0),w),np.minimum(np.maximum(l-f,0),w),np.full(n-1,U),0]
  opt=linprog(np.r_[np.zeros(n),-np.ones(n),np.zeros(n)],A_eq=mat,b_eq=np.zeros(n),bounds=np.c_[np.zeros(3*n),bnd],method='highs')
  assert opt.success
  d=sim(name,p,k)[y,1]
  rows.append([name,p,k,2000+y,n,d,-opt.fun,abs(d+opt.fun)])
  assert abs(d+opt.fun)<1e-5
a=pd.DataFrame(rows,columns=['case','P','k','year','hours','greedy','LP','error']);a.to_csv('lpcheck.csv',index=False)
print(len(a),a.error.max())
