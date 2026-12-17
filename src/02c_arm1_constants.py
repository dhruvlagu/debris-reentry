import json, pandas as pd

SRC = "data/raw/Kp_ap_Ap_SN_F107_since_1932.txt"
df = pd.read_csv(SRC, sep=r"\s+", comment="#", header=None, usecols=[0, 1, 2, 23, 25],
                 names=["y", "m", "d", "Ap", "F107"])
df["date"] = pd.to_datetime(dict(year=df.y, month=df.m, day=df.d))
df = df.set_index("date").sort_index()
df = df.reindex(pd.date_range(df.index.min(), df.index.max(), freq="D"))
f = df.F107.where(df.F107 >= 0)
ap = df.Ap.where(df.Ap >= 0)
f81 = f.rolling(81, min_periods=78).mean()

def block(a, b):
    s = slice(a, b)
    return dict(F107_obs=round(float(f[s].mean()), 4), n_F107=int(f[s].notna().sum()),
                F107_81=round(float(f81[s].mean()), 4), n_F107_81=int(f81[s].notna().sum()),
                Ap=round(float(ap[s].mean()), 4), n_Ap=int(ap[s].notna().sum()))

out = dict(pre2015=block(None, "2014-12-31"), train=block("2015-01-01", "2022-12-31"))
json.dump(out, open("data/frozen/step2/arm1_constants_repro.json", "w"), indent=2)
print(json.dumps(out, indent=2))
