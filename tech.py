import model as m,roof,numpy as np,pandas as pd,json,pvlib as pv
from scipy.optimize import brentq
def read(f):
 t=pd.DataFrame(json.load(open('source/'+f+'.json'))['hourly'])
 return t.set_index(pd.to_datetime(t.pop('time')).dt.tz_localize('Asia/Shanghai'))
d=pd.concat([read('wx'),read('end').iloc[:1]])
ta=d.temperature_2m.rolling(2).mean().iloc[1:].values
d=d.iloc[1:].copy();d.index-=pd.Timedelta(minutes=30)
sun=pv.solarposition.get_solarposition(d.index,39.9,116.4,altitude=55)
z,az=sun.apparent_zenith,sun.azimuth
def poa(beta):
 po=pv.irradiance.get_total_irradiance(beta,180,z,az,d.direct_normal_irradiance,d.shortwave_radiation,d.diffuse_radiation,albedo=.2,model='perez',dni_extra=pv.irradiance.get_extra_radiation(d.index),airmass=pv.atmosphere.get_relative_airmass(z))
 diff=pv.iam.martin_ruiz_diffuse(beta,a_r=.16)
 ge=(po.poa_direct*pv.iam.martin_ruiz(pv.irradiance.aoi(beta,180,z,az),a_r=.16)+po.poa_sky_diffuse*diff['sky']+po.poa_ground_diffuse*diff['ground']).fillna(0).clip(lower=0)
 tc=ta+25*po.poa_global.fillna(0).clip(lower=0)/800
 return ge.to_numpy(),tc.to_numpy()
def fit(beta,r):
 cells=[roof.fit(550,beta,.2,h,r.length_m,r.width_m) for h in [0,1]]
 for h,C in enumerate(cells): coords[r.id+'_'+str(beta)+'_'+str(h)]=C
 return [len(i) for i in cells]
orig=m.F.copy()
rows=[];grid=[];coords={}
for beta in [30,10]:
 ge,tc=poa(beta)
 for r in pd.read_csv('modules.csv').itertuples():
  m.F=np.ascontiguousarray((ge/1000*(1+r.gamma*(tc-25))*.86*.9696852969106448).clip(0))
  m.sim.cache_clear()
  nh,nv=fit(beta,r);t=max(nh,nv);P=t*18*r.kW
  if beta==30 and r.id=='T': assert np.allclose(orig,m.F) and t==36
  def delta(a):
   m.L['mix']=m.L['A']+a*m.L['R'];m.sim.cache_clear()
   return m.values('mix',P)[0]
  shares=np.linspace(0,1,101)
  ix=np.where(np.diff(np.sign([delta(a) for a in shares])))[0]
  assert len(ix)==1
  j=ix[0];root=brentq(delta,shares[j],shares[j+1])
  for name in 'ABC':
   net=np.zeros((t+1,19))
   for i in range(t+1):
    pp=18*i*r.kW
    for k in range(19):
     net[i,k]=m.values(name,pp,k)[1]
   assert (np.diff(net,n=2,axis=1)<1e-5).all() and (net[:,-1]<net[:,-2]).all()
   ix,k=np.unravel_index(net.argmax(),net.shape)
   u=net[-1].argmax();v=m.sim(name,P,int(u)); gen=v[:,2].mean();dis=v[:,1].mean()
   for i in range(t+1):
    grid.append([beta,r.id,name,i,18*i*r.kW,net[i,:].argmax(),net[i,:].max(),net[i,0]])
   rows.append([beta,r.id,name,nh,nv,t,P,t*r.kg,gen,v[:,0].mean(),u,dis,net[-1,u]-net[-1,0],ix*18*r.kW,k,net.max(),net.max()-net[:,0].max(),root if name=='A' else np.nan])
o=pd.DataFrame(rows,columns='tilt id case horiz vert per_roof kWp kg_per_roof gen direct retrofit_k discharge retrofit_gain new_P new_k new_NPV new_gain alpha'.split())
for i,r in o.iterrows():
 base=o[(o.tilt==r.tilt)&(o['case']==r['case'])&(o.id=='T')].iloc[0]
 d0=pd.DataFrame([g for g in grid if g[:3]==[r.tilt,r.id,r['case']] and g[4]>0])
 o.loc[i,'premium_yuan_per_kWp']=max((d0[6]-base.new_NPV)/d0[4])
o.to_csv('tech.csv',index=False)
pd.DataFrame(grid,columns='tilt id case per_roof P opt_k best_NPV pv_NPV'.split()).to_csv('tech_grid.csv',index=False)
json.dump(coords,open('tech_layout.json','w'))
print(o[o.case=='A'].round(5).to_string(index=False))
