import os,json,pandas as pd,numpy as np,pvlib
D='source'
LAT,LON,ALT=39.9,116.4,55
P=dict(NOCT=45,gamma=-0.0029,sys_loss=0.14)
def load_tmy():
    d = json.load(open(os.path.join(D, 'tmy_beijing.json')))
    h = pd.DataFrame(d['outputs']['tmy_hourly'])
    # PVGIS TMY time stamps are UTC; irradiance_time_offset 0.5 h -> evaluate sun at HH:30 UTC
    t_utc = pd.date_range('2023-01-01 00:30', periods=8760, freq='h', tz='UTC')
    h.index = t_utc
    return h

def pv_profile(tilt, tmy=None, irr_scale=1.0, R=1.2):
    """returns hourly arrays in LOCAL time (UTC+8): f (kW/kWp AC before clipping), poa (W/m2), Tc, Ta"""
    h = tmy if tmy is not None else load_tmy()
    sol = pvlib.solarposition.get_solarposition(h.index, LAT, LON, altitude=ALT)
    dni_extra = pvlib.irradiance.get_extra_radiation(h.index)
    am = pvlib.atmosphere.get_relative_airmass(sol['apparent_zenith'])
    ghi, dni, dhi = h['G(h)']*irr_scale, h['Gb(n)']*irr_scale, h['Gd(h)']*irr_scale
    poa = pvlib.irradiance.get_total_irradiance(tilt, 180.0, sol['apparent_zenith'], sol['azimuth'],
            dni, ghi, dhi, dni_extra=dni_extra, airmass=am, model='perez', albedo=0.2)
    aoi = pvlib.irradiance.aoi(tilt, 180.0, sol['apparent_zenith'], sol['azimuth'])
    iam_b = pvlib.iam.martin_ruiz(aoi, a_r=0.16)
    _d = pvlib.iam.martin_ruiz_diffuse(tilt, a_r=0.16)
    iam_d, iam_g = (_d['sky'], _d['ground']) if isinstance(_d, dict) else _d
    geff = (poa['poa_direct']*iam_b + poa['poa_sky_diffuse']*iam_d + poa['poa_ground_diffuse']*iam_g).fillna(0).clip(lower=0)
    G = poa['poa_global'].fillna(0).clip(lower=0)
    Ta = h['T2m'].values
    Tc = Ta + (P['NOCT']-20)/800.0*G.values            # eq.(3)
    pdc = geff.values/1000.0*(1+P['gamma']*(Tc-25))    # eq.(2), kW/kWp
    f = np.clip(pdc*(1-P['sys_loss']), 0, None)
    # shift UTC -> local (UTC+8): local index i = utc index i-8
    roll = lambda a: np.roll(np.asarray(a), 8)
    return dict(f=roll(f), poa=roll(G.values), geff=roll(geff.values), Tc=roll(Tc), Ta=roll(Ta),
                pdc=roll(pdc), ghi=roll(ghi.values))


raw=pv_profile(30)['f'].sum()
ref=json.load(open('source/pvcalc_t30.json'))['outputs']['totals']['fixed']['E_y']
print(raw,ref,ref/raw)
assert abs(ref/raw-.9696852969106448)<1e-7
