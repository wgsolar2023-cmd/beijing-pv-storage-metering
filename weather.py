import pandas as pd,numpy as np,pvlib as pv,json
def read(f):
 t=pd.DataFrame(json.load(open('source/'+f+'.json'))['hourly'])
 return t.set_index(pd.to_datetime(t.pop('time')).dt.tz_localize('Asia/Shanghai'))
d=pd.concat([read('wx'),read('end').iloc[:1]])
assert d.index.equals(pd.date_range('2000','2025',freq='h',tz='Asia/Shanghai')) and not d.isna().any().any()
ta=d.temperature_2m.rolling(2).mean().iloc[1:].values
d=d.iloc[1:].copy();d.index-=pd.Timedelta(minutes=30)
sun=pv.solarposition.get_solarposition(d.index,39.9,116.4,altitude=55)
z,az=sun.apparent_zenith,sun.azimuth
g=d.shortwave_radiation
assert min(g)>=0
po=pv.irradiance.get_total_irradiance(30,180,z,az,d.direct_normal_irradiance,g,d.diffuse_radiation,albedo=.2,model='perez',dni_extra=pv.irradiance.get_extra_radiation(d.index),airmass=pv.atmosphere.get_relative_airmass(z))
diff=pv.iam.martin_ruiz_diffuse(30,a_r=.16);di,gr=diff["sky"],diff["ground"]
ge=(po.poa_direct*pv.iam.martin_ruiz(pv.irradiance.aoi(30,180,z,az),a_r=.16)+po.poa_sky_diffuse*di+po.poa_ground_diffuse*gr).fillna(0).clip(lower=0)
tc=ta+25*po.poa_global.fillna(0).clip(lower=0)/800
f=(ge/1000*(1-.0029*(tc-25))*.86*.9696852969106448).clip(lower=0)
idx=d.index
q=pd.DataFrame(dict(ghi=g,f=f,Ta=ta),index=idx)
q.to_csv('weather.csv.gz')
v=q.groupby(q.index.year).agg(hours=("ghi","size"),GHI=("ghi","sum"),Y=("f","sum"),T=("Ta","mean"));v.GHI/=1000;v.index.name="year";v.to_csv("annual.csv")
