import numpy as np,pandas as pd
a=pd.read_csv("monthly.csv").iloc[4:16]
w=pd.read_csv("weather.csv.gz",index_col=0,parse_dates=True)
t=w.index; assert len(t)==219168 and not w.isna().any().any()
days=t[::24]; h=np.arange(24)
def norm(x):return x/x.sum(axis=-1,keepdims=True)
def building(d):return np.repeat(a[d].values[days.month-1],24).reshape(-1,24)
night=(h<6)|(h>=18)
li=norm(np.where(night,2.,1.))
lift=norm(np.select([((h>=7)&(h<=9))|((h>=17)&(h<=20)),(h<6)|(h>=23)],[2.,.3],default=1.))
l,e=building('light'),building('lift')
flat=(l+e)/24
A=l*li+e*lift
seas=np.select([days.month.isin([6,7,8]),days.month.isin([12,1,2])],[2,4],default=0)+(days.weekday>=5)
Q=np.array([2.89,3.35,4.46,5.19,3.67,4.26])[seas]*2800
u=norm(np.array([.55,.45,.4,.38,.38,.42,.6,.85,.8,.7,.68,.75,.85,.75,.68,.66,.7,.85,1.05,1.25,1.35,1.25,1,.75]))
temp=w.Ta.values.reshape(-1,24)
cool=np.maximum(temp-24,0)*np.array([.8]*7+[.4]*11+[1.]*6)
home=norm(u+cool/240)*Q[:,None]
assert np.max(abs(home.sum(1)-Q))<1e-6
profiles={'A':A,'B':A+(building('other')+building('pump'))/24,'C':A+home,'R':home,'flat':flat,'day':(l+e)*norm(np.where(night,1.,2.)),'night':(l+e)*li,'pixlow':A*(l+e-4*1e4/544)/(l+e),'pixhigh':A*(l+e+4*1e4/544)/(l+e),'Cearly':A+np.roll(home,-2,axis=1),'Clate':A+np.roll(home,2,axis=1),'A20':A*1500/2800,'C20':(A+home)*1500/2800,'Ccity':A+home*2895.93/(1991595/1500)}
out=pd.DataFrame({k:v.ravel() for k,v in profiles.items()},index=t)
out['f']=w.f
out.groupby(t.year).sum().to_csv('annual_load.csv')
out.to_csv('inputs25.csv.gz')
out.loc['2021'].to_csv('profiles2021.csv')
print(out.loc['2021'].sum().round(3));print(out.loc['2021'].groupby(out.loc['2021'].index.month).sum().iloc[:,0:3])
