from model import *
def mix(a,p=369.36):
 name='mix'+str(a)
 L[name]=L['A']+a*L['R']
 v=values(name,p)
 del L[name]
 return v[0]
cross=[]
for p in [205.2,348.84,369.36,379.62,410.4,820.8]:
 a=np.arange(101)/100
 y=np.array([mix(i,p) for i in a])
 rts=[brentq(lambda i:mix(i,p),a[j],a[j+1]) for j in np.where(np.diff(np.sign(y)))[0]]
 print('mix',p,rts)
 cross.extend([[p,i,v,rts[0] if rts else None] for i,v in zip(a,y)])
pd.DataFrame(cross,columns=['P','share','delta','root']).to_csv('share.csv',index=False)
rows=[]
for name in ['A','B','C','flat','day','night','pixlow','pixhigh','Cearly','Clate','A20','C20','Ccity']:
 step=10.26 if not name.endswith('20') else 11.4
 for cap in ([34,36,37,40,80,120] if name in 'ABC' else [36]):
  m=np.array([[values(name,p,k)[:2] for k in range(19)] for p in np.arange(cap+1)*step])
  net=m[:,:,1];u,v=np.unravel_index(net.argmax(),net.shape)
  best=net[u,v];fixed=net[-1].argmax()
  rows.append([name,cap,cap*step,fixed,m[-1,1,0],m[-1,fixed,0],u*step,v,best,net[:,0].argmax()*step,net[:,0].max(),best-net[:,0].max(),net[:,1].max()-net[:,0].max(),best-net[-1,fixed],np.where(net.max(axis=0)>=best-.01*abs(best))[0].tolist()])
pd.DataFrame(rows,columns=['case','blocks','cap','retrofit_k','delta1','retrofit_gain','new_P','new_k','new_NPV','pvonly_P','pvonly_NPV','gain','G1','regret','within1pct']).to_csv('design.csv',index=False)
rows=[];annual=[]
for name in 'ABC':
 for life,fade in product([10,12,15],[0,.01,.02]):
  for k in [0,1,2,3,4]:
   b=sim(name,369.36,k,life,fade)
   for t,v in enumerate(b):
    annual.append([name,life,fade,k,2000+t,*v])
  for r,price,cost in product([.05,.08,.1],[.4633,.4733,.4883,.5103],[480,640,800]):
   for salv in [0,1]:
    v=values(name,369.36,1,life,fade,r,price,cost,1.,salv)
    rows.append([name,life,fade,r,price,cost,salv,v[0]])
pd.DataFrame(annual,columns=['case','life','fade','k','year','direct','dis','gen','end_SOC','charge','peak_SOC']).to_csv('annual_flow.csv',index=False)
pd.DataFrame(rows,columns=['case','life','fade','rate','price','cost','salvage','delta']).to_csv('salvage.csv',index=False)
