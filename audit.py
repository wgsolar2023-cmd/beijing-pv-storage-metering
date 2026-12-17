import numpy as np,pandas as pd
w=pd.read_csv('inputs25.csv.gz',parse_dates=True,index_col=0)
g=pd.read_csv('grid.csv');a=pd.read_csv('annual_flow.csv')
assert len(w)==219168 and w.index.is_unique and w.notna().all().all()
assert w.index.equals(pd.date_range('2000-01-01 00:30:00+08:00',periods=219168,freq='h'))
assert np.allclose(w.A+w.R,w.C)
assert len(g)==972 and not g.hit18.any() and g.maxLast.max()<0
assert not g.duplicated(['case','life','fade','rate','price','cost']).any()
assert len(a)==3375
err=[]
for z in g.itertuples():
 s=a[(a.case==z.case)&(a.life==z.life)&(a.fade==z.fade)&(a.k==1)]
 v=-257*z.cost
 for i,r in enumerate(s.itertuples(),1):
  v+=(z.price*r.dis-2570-(z.cost*257 if i%z.life==0 and i<25 else 0))/(1+z.rate)**i
 err.append(abs(v-z.delta36))
assert max(err)<1e-5
print('972 first-cabinet scenarios at 369.36 kWp: independent cash flow residual (CNY)',max(err))
assert (g.jointGain36>=0).all() and ((g.k36>0)==(g.delta36>0)).all()
assert (g.jointK36>0).equals(g.jointG136>0)
print('Largest 18th cabinet incremental NPV (CNY)',g.maxLast.max())
e=pd.read_csv('lpcheck.csv')
assert e.error.max()<1e-5 and len(e)==32
print('LP validations',len(e),'max kWh error',e.error.max())
b=pd.read_csv('base.csv');assert len(b)==3*121*19
print('base maximum positive concavity violation',b.groupby(['case','P']).NPV.apply(lambda t: max(0,np.diff(t,n=2).max())).max())
for n in 'ABC':
 t=g[(g.case==n)&(g.cost==640)&(g.price==.4883)&(g.rate==.08)&(g.fade==.01)&(g.life==15)].iloc[0]
 u=b[(b.case==n)&(b.P<=369.361)]
 assert abs(t.jointGain36-u.NPV.max()+u[u.k==0].NPV.max())<1e-6
 print(n,'joint positive',sum(g[g.case==n].jointK36>0),'existing positive',sum(g[g.case==n].delta36>0))
print('annual energy 2021',w.loc['2021',['A','B','C','R']].sum().round(4).to_dict())

rot=pd.read_csv('rotation.csv')
assert len(rot)==75
for n,k,j in zip('ABC',[3,2,0],[1,1,0]):
 s=rot[rot.case==n]
 assert s.start.nunique()==25 and s.retrofit_k.eq(k).all() and s.new_k.eq(j).all()
t=pd.read_csv('weektest.csv')
assert len(t)==336 and t.delta_full.max()<0 and t.share.min()>.18 and t.share.max()<.31
x=pd.read_csv('whole.csv').set_index('case')
assert len(x)==4 and (x.loc[['C','D'],'surplus25_kWh']==0).all()
f=np.minimum(.99*.996**(w.index.year.to_numpy()-2000)*w.f.values,1/1.2)
assert abs(x.loc['A','no_surplus_share']-((369.36*f-w.A)/w.R).max())<1e-9
assert np.isclose(x.loc['C','load2021'],w.loc['2021','C'].sum())
p=pd.read_csv('share.csv');v=p[np.isclose(p.P,369.36)]
assert .2392<v.root.min()<.2393 and v.iloc[24].delta<0<v.iloc[23].delta
print('25 rotations, 336 week shifts and full-load checks passed.')
bounds=pd.read_csv('bounds.csv')
assert bounds.retrofit_k.tolist()==[3,3,3,4]
assert bounds.fixed_positive.tolist()==[291,296,298,300]
assert bounds.joint_positive.eq(166).all() and bounds.joint_only.eq(0).all()
assert np.isclose(bounds.iloc[1].no_surplus,x.loc['A','no_surplus_share'])
assert all(bounds.econ<bounds.no_surplus)
for n,N,M in [('A',296,166),('B',276,173),('C',0,0)]:
 z=g[g.case==n];assert (z.delta36>0).sum()==N and (z.jointGain36>0).sum()==M
 r=pd.read_csv('design.csv')
 r=r[(r.case==n)&(r.blocks==36)].iloc[0]
 f=b[(b.case==n)&(np.isclose(b.P,369.36))]
 assert np.isclose(r.retrofit_gain,f.delta.max()) and abs((r.new_NPV-f.NPV.max())-r.regret)<.01
print('All paper comparisons checked at the primary cap of 369.36 kWp.')

tech=pd.read_csv('tech.csv')
assert len(tech)==24 and tech[['tilt','id','case']].drop_duplicates().shape[0]==24
assert np.allclose(tech[['horiz','vert']].max(axis=1),tech.per_roof)
X=tech[(tech['case']=='A')&(tech.tilt==30)].set_index('id')
assert np.allclose(X.loc[['T','H','L','X'],'kWp'],[369.36,434.16,362.88,440.64])
assert np.allclose(X.loc[['T','H','L','X'],'new_P'],[215.46,205.02,211.68,208.08])
assert np.isclose(X.loc['T','alpha'],bounds.iloc[1].econ)
assert X.loc[['T','H','L','X'],'retrofit_k'].tolist()==[3,4,3,4]
grid2=pd.read_csv('tech_grid.csv')
for i,row in tech.iterrows():
 z=grid2[(grid2.tilt==row.tilt)&(grid2.id==row.id)&(grid2.case==row.case)]
 b0=tech[(tech.tilt==row.tilt)&(tech.id=='T')&(tech.case==row.case)].iloc[0]
 assert np.isclose(row.new_NPV,z.best_NPV.max()) and abs((z.best_NPV-row.premium_yuan_per_kWp*z.P).max()-b0.new_NPV)<1e-4
u=pd.read_csv('limit.csv')
l=pd.read_csv('limit_annual.csv')
assert len(l)==175 and np.allclose(l.discharge,(l.from_curtail+l.from_sale)*.9)
assert np.allclose(l.gross_yuan,l.discharge*.4883-l.from_sale*.2)
for e in u.itertuples():
 v=l[l.fraction==e.fraction].sort_values('year')
 f=-257*640
 for j,bg in enumerate(v.gross_yuan,1):f+=(bg-2570-257*640*(j==15))/(1.08**j)
 assert abs(f-e.gain)<1e-4
assert np.allclose(u.gain.iloc[[0,4,5,6]],[122150.41,86434.51,-713.28,-44375.43],atol=.01)
print('24 module cases, equal-NPV cost premiums, and 175 annual export-limit LP cases checked.')
print('ALL CHECKS PASSED')
