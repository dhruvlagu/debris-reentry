#!/usr/bin/env python3
"""Step 2: hash all inputs, write manifest, build point-in-time tables.

Run from repo root:  python3 src/02_freeze.py [--lag 24] [--snapshot 2026-12-12]
Never writes inside data/raw. Output: data/frozen/step2/
"""
import argparse, csv, hashlib, re, sys
from pathlib import Path
import pandas as pd

ROOT = Path(".")
OUT = ROOT / "data/frozen/step2"
CAND = ROOT / "data/frozen/candidates.csv"
TLE = ROOT / "data/frozen/tle_merged_dupfilt.csv"
GFZ = ROOT / "data/raw/Kp_ap_Ap_SN_F107_since_1932.txt"
HORIZONS = (30, 14)
GZ = {"method": "gzip", "mtime": 0}  # byte-identical reruns


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def known_hashes():
    """Parse CHECKSUMS.txt lines holding a 64-hex hash and a path."""
    out, f = {}, ROOT / "CHECKSUMS.txt"
    if f.exists():
        for line in f.read_text().splitlines():
            toks = line.replace("|", " ").split()
            hx = [t for t in toks if re.fullmatch(r"[0-9a-fA-F]{64}", t)]
            paths = [t.lstrip("*") for t in toks if "/" in t or "." in t]
            if hx and paths:
                out[paths[-1].removeprefix("./")] = hx[0].lower()
    return out


def manifest(snapshot):
    old, rows, bad, seen = known_hashes(), [], [], set()
    for base in ("data/raw", "data/frozen"):
        for p in sorted((ROOT / base).rglob("*")):
            if not p.is_file() or OUT in p.parents or p.name.startswith("."):
                continue
            rel, h = p.as_posix(), sha256(p)
            seen.add(rel)
            status = "NEW" if rel not in old else "MATCH" if old[rel] == h else "MISMATCH"
            if status == "MISMATCH":
                bad.append(rel)
            lines = ""
            if p.suffix in (".csv", ".txt", ".json"):
                with open(p, "rb") as f:
                    lines = sum(1 for _ in f)
            rows.append([snapshot, rel, p.stat().st_size, lines, h, status])
    for rel in old:
        if rel.startswith("data/") and rel not in seen and not rel.startswith(OUT.as_posix()):
            rows.append([snapshot, rel, "", "", old[rel], "MISSING"])
            bad.append(rel)
    with open(OUT / "manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("snapshot path bytes newline_count sha256 vs_CHECKSUMS".split())
        w.writerows(rows)
    print(pd.Series([r[-1] for r in rows]).value_counts().to_string())
    if bad:
        sys.exit("STOP, hash mismatch or missing: " + ", ".join(bad))


def col(df, *names):
    low = {c.lower(): c for c in df.columns}
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    sys.exit(f"No column among {names}. Found: {list(df.columns)}")


def utc(s):
    return pd.to_datetime(s, utc=True, format="ISO8601")


def read_gfz():
    rows = []
    for line in GFZ.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        x = line.split()
        assert len(x) == 28, f"Unexpected GFZ layout: {line}"
        rows.append((f"{x[0]}-{x[1]}-{x[2]}", float(x[23]), float(x[25]), int(x[27])))
    g = pd.DataFrame(rows, columns=["date", "ap", "f107_obs", "d_flag"])
    g["date"] = utc(g["date"])
    g = g.set_index("date").replace({"ap": {-1: float("nan")}, "f107_obs": {-1: float("nan")}})
    # Trailing window only. A centered 81-day mean would read 40 future days.
    g["f107_81d_trailing"] = g["f107_obs"].rolling(81, min_periods=78).mean()  # up to 3 blank days
    # Blank day: reuse the last observed value (past only, never interpolate).
    g["f107_filled"] = g["f107_obs"].isna()
    g["f107_obs"] = g["f107_obs"].ffill()
    return g


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--lag", type=float, default=24, help="TLE publication lag, hours")
    a.add_argument("--snapshot", default="2026-12-12")
    args = a.parse_args()
    lag = args.lag
    OUT.mkdir(parents=True, exist_ok=True)
    manifest(args.snapshot)

    c = pd.read_csv(CAND, low_memory=False)
    cid, cdec = col(c, "NORAD_CAT_ID", "norad_id", "norad"), col(c, "DECAY", "decay_date")
    t = pd.read_csv(TLE, low_memory=False)
    tid, tep = col(t, "NORAD_CAT_ID", "norad_id", "norad"), col(t, "EPOCH")
    t = t[[tid, tep]].rename(columns={tid: "norad_id", tep: "epoch"})
    t["epoch"] = utc(t["epoch"])
    t["available_at"] = t["epoch"] + pd.Timedelta(hours=lag)

    f = c[[cid, cdec]].rename(columns={cid: "norad_id", cdec: "decay_date"})
    assert f.norad_id.is_unique, "Duplicate IDs in candidates"
    f = f[utc(f["decay_date"]) <= pd.Timestamp("2025-12-31", tz="UTC")]  # Amendment 26
    print("in-scope candidates:", len(f), "(expect 5601)")
    f["label_time"] = utc(f["decay_date"]).dt.normalize() + pd.Timedelta(hours=12)
    f = pd.concat([f.assign(horizon_d=h) for h in HORIZONS], ignore_index=True)
    f["issue_time"] = f["label_time"] - pd.to_timedelta(f["horizon_d"], unit="D")

    keys = ["norad_id", "horizon_d", "issue_time"]
    rec = f[keys].merge(t, on="norad_id")
    rec = rec[rec.available_at <= rec.issue_time]
    assert (rec.available_at <= rec.issue_time).all()

    s = rec.assign(in14=rec.available_at > rec.issue_time - pd.Timedelta(days=14))
    s = s.groupby(["norad_id", "horizon_d"]).agg(
        n_tle=("epoch", "size"), n_tle_14d=("in14", "sum"),
        first_epoch=("epoch", "min"), last_epoch=("epoch", "max")).reset_index()
    f = f.merge(s, how="left", on=["norad_id", "horizon_d"])
    f[["n_tle", "n_tle_14d"]] = f[["n_tle", "n_tle_14d"]].fillna(0).astype(int)
    f["meets_3_in_14d"] = f.n_tle_14d >= 3

    # A UTC day is usable only after it has ended (daily Ap is complete then).
    g = read_gfz()
    f["last_sw_day"] = f.issue_time.dt.normalize() - pd.Timedelta(days=1)
    f = f.join(g[["ap", "f107_obs", "f107_81d_trailing", "f107_filled", "d_flag"]], on="last_sw_day")
    assert (f.last_sw_day + pd.Timedelta(days=1) <= f.issue_time).all()

    f.to_csv(OUT / f"pit_forecasts_L{int(lag)}.csv", index=False)
    rec.to_csv(OUT / f"pit_tle_records_L{int(lag)}.csv.gz", index=False, compression=GZ)

    # Oracle (arm 3): post-issue values, kept in a separate file on purpose.
    o = []
    for r in f.itertuples():
        w = g.loc[r.issue_time.normalize():r.label_time.normalize(), ["ap", "f107_obs"]]
        o.append(w.reset_index().assign(norad_id=r.norad_id, horizon_d=r.horizon_d))
    pd.concat(o).to_csv(OUT / "ORACLE_sw_arm3.csv.gz", index=False, compression=GZ)

    print(f"forecasts={len(f)} tle_links={len(rec)}")
    print(f.groupby("horizon_d").meets_3_in_14d.sum().to_string())
    print("missing space weather:", int(f[["ap", "f107_81d_trailing"]].isna().any(axis=1).sum()))
    for p in sorted(OUT.iterdir()):
        if p.name != "outputs.sha256":
            print(sha256(p), p.as_posix())
    (OUT / "outputs.sha256").write_text("".join(
        f"{sha256(p)}  {p.as_posix()}\n" for p in sorted(OUT.iterdir())
        if p.name != "outputs.sha256"))


if __name__ == "__main__":
    main()
