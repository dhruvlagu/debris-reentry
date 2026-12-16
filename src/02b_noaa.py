#!/usr/bin/env python3
"""Step 2b: read NOAA 27-day outlooks straight from the tarballs (raw stays untouched).

Run from repo root:  python3 src/02b_noaa.py
Needs: pip install pypdf
Days past the end of an outlook are NOT filled here (fill rule not yet chosen).
"""
import hashlib, io, re, tarfile
from pathlib import Path
import pandas as pd
from pypdf import PdfReader

RAW = Path("data/raw/noaa_weekly")
PIT = Path("data/frozen/step2/pit_forecasts_L24.csv")
OUT = Path("data/frozen/step2")
E = r"(\d{1,2})(?:\s+([A-Z][a-z]{2}))?\s+(\d{2,3})\s+(\d{1,3})\s+(\d)"
ROW = re.compile(rf"^\s*{E}(?:\s+{E})?\s*$")


def parse(blob):
    pages = [p.extract_text() or "" for p in PdfReader(io.BytesIO(blob)).pages]
    m = re.search(r"SWPC PRF\s*(\d{3,4})\s+(\d{1,2}\s+[A-Za-z]+\s+\d{4})", "\n".join(pages[:2]))
    if not m:
        raise ValueError("no issue number/date")
    prf, issued = int(m[1]), pd.Timestamp(" ".join(m[2].split()), tz="UTC")
    for text in pages:
        if not re.search(r"(Twenty[\s-]*seven|27)[\s-]*Day\s+Outlook", text, re.I) or "10.7" not in text:
            continue
        left, right = [], []
        for line in text.splitlines():
            r = ROW.match(line)
            if r:
                g = r.groups()
                left.append(g[:5])
                if g[5]:
                    right.append(g[5:])
        rows = left + right
        if len(rows) != 27:
            continue
        day, mon = rows[0][0], rows[0][1]
        # coerce: 29 Feb does not exist in every neighboring year
        opts = [pd.to_datetime(f"{day} {mon} {issued.year + k}", format="%d %b %Y", errors="coerce", utc=True)
                for k in (-1, 0, 1)]
        opts = [d for d in opts if not pd.isna(d)]
        start = min(opts, key=lambda d: abs(d - issued))
        out = []
        for i, (d, _, f107, ap, kp) in enumerate(rows):
            target = start + pd.Timedelta(days=i)
            if target.day != int(d):
                raise ValueError(f"dates not consecutive at row {i}")
            out.append((prf, issued, target, int(f107), int(ap), int(kp)))
        return prf, out
    raise ValueError("no 27-row outlook table")


def main():
    issues, failed, conflicts = {}, [], []
    for tar in sorted(RAW.glob("*.tar.gz")):
        with tarfile.open(tar) as t:
            for mem in t.getmembers():
                name = Path(mem.name).name
                if not (mem.isfile() and name.lower().endswith(".pdf") and not name.startswith("._")):
                    continue
                try:
                    prf, rows = parse(t.extractfile(mem).read())
                except Exception as e:
                    failed.append((tar.name, mem.name, str(e)))
                    continue
                if prf in issues and issues[prf] != rows:
                    conflicts.append(prf)
                issues.setdefault(prf, rows)
        print(tar.name, "unique issues so far:", len(issues), "failed so far:", len(failed), flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    o = pd.DataFrame([r for k in sorted(issues) for r in issues[k]],
                     columns="prf issued target_date f107 ap kp_max".split())
    o.to_csv(OUT / "noaa_outlook.csv", index=False)
    pd.DataFrame(failed, columns="tar member error".split()).to_csv(OUT / "noaa_failed.csv", index=False)

    d = o.drop_duplicates("prf")[["prf", "issued"]].sort_values("issued")
    gaps = d.issued.diff().dt.days
    print("first:", d.issued.min().date(), "last:", d.issued.max().date())
    print("gaps over 8 days:", [(str(x.date()), int(g)) for x, g in zip(d.issued, gaps) if g > 8])
    print("conflicting duplicates:", conflicts, "| failed files:", len(failed))

    f = pd.read_csv(PIT, parse_dates=["issue_time", "label_time"])
    # Published Mondays during the day: usable from 00:00 UTC the next day.
    d["usable_from"] = d.issued + pd.Timedelta(days=1)
    for c in ("usable_from", "issued"):
        d[c] = d[c].astype("datetime64[ns, UTC]")
    f["issue_time"] = f.issue_time.astype("datetime64[ns, UTC]")
    j = pd.merge_asof(f[["norad_id", "horizon_d", "issue_time"]].sort_values("issue_time", kind="stable"),
                      d.sort_values("usable_from"), left_on="issue_time", right_on="usable_from")
    j["age_days"] = (j.issue_time.dt.normalize() - j.issued).dt.days
    end = o.groupby("prf").target_date.max()
    covered = (j.prf.map(end) - j.issue_time.dt.normalize()).dt.days + 1
    j["days_missing"] = (j.horizon_d + 1 - covered).clip(lower=0)
    j.sort_values(["norad_id", "horizon_d"]).to_csv(OUT / "pit_outlook_arm2.csv", index=False)
    print("forecasts with no outlook:", int(j.prf.isna().sum()), "| max age (days):", j.age_days.max())
    print(j.groupby("horizon_d").days_missing.describe()[["mean", "min", "max"]].to_string())
    for p in ("noaa_outlook.csv", "pit_outlook_arm2.csv"):
        print(hashlib.sha256((OUT / p).read_bytes()).hexdigest(), (OUT / p).as_posix())


if __name__ == "__main__":
    main()
