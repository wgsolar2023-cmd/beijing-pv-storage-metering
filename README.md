# Metering boundaries and storage for residential PV in Beijing

Hourly simulation of rooftop PV and battery storage for a Beijing housing estate, comparing which loads PV may offset and whether storage is added to existing PV or sized together with new PV.

北京住宅小区屋顶光伏配储的逐时模拟：比较不同计量边界（光伏可抵扣哪些负荷），以及既有光伏增配储能与新建光储联合选型两类决策。

## Run

```sh
pip install -r requirements.txt
python3 audit.py               # checks the archived tables, seconds
bash reproduce.sh              # full rebuild, about 4 minutes; needs g++
```

## Check

On 17 December 2026 `reproduce.sh` was run in a copy of this folder. All 28 result tables matched the archived ones (relative tolerance 1e-6), and `audit.py` ended with "ALL CHECKS PASSED".

## Contents

- scripts, inputs and result tables are in one folder; `REPRODUCTION.md` (Chinese) explains each file
- `source/` weather archives

## Data

This is the 15 December 2026 version. The robustness checks added to the manuscript later (storage sizing with NASA POWER irradiance, the Miyun station comparison, and the 11 household PV records) are not covered. Loads are synthetic. Weather: Open-Meteo ERA5 (CC BY 4.0), NASA POWER, PVGIS.

Archive of the paper: https://doi.org/10.5281/zenodo.25240884

## Licence and AI use

Code: MIT (`LICENSE`). Third-party data keep their source terms. AI tools helped write this code; see `AI_ASSISTANCE.md`.

Author: Gang Wang (WG Solar Pte Ltd, Singapore), ORCID [0009-0005-6614-9558](https://orcid.org/0009-0005-6614-9558)
