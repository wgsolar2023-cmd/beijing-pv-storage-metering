from model import *
from concurrent.futures import ProcessPoolExecutor
pvs=np.arange(121)*18*.57
def run(args):
 name,life,fade=args
 m=np.array([[sim(name,p,k,life,fade)[:,:2] for k in range(19)] for p in pvs])
 first=np.diff(m[:,:,:,1],axis=1)
 assert np.max(np.diff(first,axis=1))<1e-6
 rows=[]
 for r,price,cost in product([.05,.08,.10],[.4633,.4733,.4883,.5103],[480,640,800]):
  w,R=factors(r,life)
  d=m[:,:,:,1]@w;inc=price*d-257*np.arange(19)*(cost*R+10*w.sum());base=price*(m[:,:, :,0]@w)-pvs[:,None]*(2700+46*w.sum())
  net=base+inc
  p,k=np.unravel_index(np.argmax(net),net.shape)
  positive=np.flatnonzero(inc[:,1]>0)
  ks=np.argmax(inc,axis=1)
  rows.append([name,life,fade,r,price,cost,pvs[positive[0]] if positive.size else np.nan,pvs[p],k,net[p,k],net[p,k]-np.max(net[:,0]),np.max(net[:,1])-np.max(net[:,0]),*(v for j in [20,34,36,37,40,80,120] for v in [inc[j,1],ks[j],net[j,ks[j]],(price*d[j,1]/257-10*w.sum())/R]),np.any(ks==18),*[v for mcap in [34,36,37,40,80,120] for v in [np.unravel_index(np.argmax(net[:mcap+1]),net[:mcap+1].shape)[1],np.max(net[:mcap+1,1])-np.max(net[:mcap+1,0]),np.max(net[:mcap+1])-np.max(net[:mcap+1,0])]],np.max(net[:,1:]-net[:,:-1],axis=0)[-1]])
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool:
  z=sum(pool.map(run,product('ABC',[10,12,15],[0,.01,.02])),[])
 a=pd.DataFrame(z,columns=['case','life','fade','rate','price','cost','first_grid','Pnew','knew','npvnew','gainnew','G1new']+[s+str(j) for j in [20,34,36,37,40,80,120] for s in ['delta','k','npv','cmax']]+['hit18']+[s+str(j) for j in [34,36,37,40,80,120] for s in ['jointK','jointG1','jointGain']]+['maxLast'])
 a.to_csv('grid.csv',index=False)
 for n,d in a.groupby('case'):
  print(n,d.shape,d.knew.value_counts().to_dict(),d.hit18.sum(),(d[['delta20','delta36','delta40','delta80','delta120','G1new']]>0).sum().to_dict(),flush=True)
