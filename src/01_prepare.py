"""Stream the official monthly ZIP, preserve raw rows, and build auditable tables.

Run from the project root: python src/01_prepare.py
No private identifiers are read or inferred. Released timestamps are hour buckets.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import unicodedata
import zipfile
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data/raw", ROOT / "data/processed"


def normalise_name(s):
    # Keep substation suffixes (_1/_2). They identify different published names.
    return unicodedata.normalize("NFKC", str(s)).strip()


def validate_stations(df, label="stations"):
    required = {"stop_id", "stop_name", "capacity", "longitude", "latitude", "category"}
    if not required.issubset(df):
        raise ValueError(f"{label}: missing columns {required - set(df)}")
    if df.empty:
        raise ValueError(f"{label}: empty table")
    if df[list(required)].isna().any().any():
        raise ValueError(f"{label}: missing required value")
    if df.stop_name.astype(str).str.strip().eq("").any():
        raise ValueError(f"{label}: blank station name")
    if df.stop_id.duplicated().any():
        raise ValueError(f"{label}: duplicate station ID; stop before merging")
    capacity = pd.to_numeric(df.capacity, errors="coerce")
    lon = pd.to_numeric(df.longitude, errors="coerce")
    lat = pd.to_numeric(df.latitude, errors="coerce")
    if capacity.isna().any() or (capacity <= 0).any():
        raise ValueError(f"{label}: capacity must be positive")
    if lon.isna().any() or lat.isna().any() or not lon.between(120, 123).all() or not lat.between(24, 26).all():
        raise ValueError(f"{label}: coordinates outside expected northern Taiwan bounds")
    if not df.category.isin(["高", "中", "低"]).all():
        raise ValueError(f"{label}: unknown category")


def safe_merge(left, right, key, how="left"):
    if right[key].isna().any() or right[key].duplicated().any():
        raise ValueError(f"nonunique or missing lookup key: {key}")
    merged = left.merge(right, on=key, how=how, validate="many_to_one", indicator=True)
    if how == "left" and len(merged) != len(left):
        raise AssertionError("left merge changed row count")
    return merged


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    bike = pd.read_csv(RAW / "bike_availability.csv", dtype={"stop_id": str})
    dock = pd.read_csv(RAW / "dock_availability.csv", dtype={"stop_id": str})
    validate_stations(bike, "bike")
    validate_stations(dock, "dock")
    station = bike.rename(columns={"category": "bike_category"})
    station = station.merge(dock[["stop_id", "category"]].rename(columns={"category": "dock_category"}),
                            on="stop_id", how="left", validate="one_to_one")
    if station.dock_category.isna().any():
        raise ValueError("some bike stations are absent from dock table")
    station["station_key"] = station.stop_name.map(normalise_name)
    if station.station_key.duplicated().any():
        raise ValueError("name normalisation is ambiguous; review manually")
    station.to_csv(OUT / "stations.csv", index=False, encoding="utf-8-sig")

    calendar = pd.read_csv(RAW / "calendar_2026.csv", dtype={"西元日期": str})
    calendar = calendar.rename(columns={"西元日期": "date", "星期": "weekday_zh", "是否放假": "holiday_code", "備註": "note"})
    calendar["date"] = pd.to_datetime(calendar.date, format="%Y%m%d").dt.strftime("%Y-%m-%d")
    if calendar.date.duplicated().any() or not calendar.holiday_code.isin([0, 2]).all():
        raise ValueError("invalid calendar keys/codes")
    calendar["is_holiday"] = (calendar.holiday_code == 2).astype(int)
    calendar["day_type"] = calendar.is_holiday.map({0: "辦公日", 1: "放假日"})

    rental_counts, type_counts, minute_counts = Counter(), Counter(), Counter()
    n_raw = n_invalid_time = n_invalid_name = n_outside = n_date_mismatch = 0
    sample_parts = []
    archive = RAW / "rentals_202606.zip"
    with zipfile.ZipFile(archive) as z:
        csv_names = [n for n in z.namelist() if n.lower().endswith(".csv") and not n.startswith("__MACOSX/")]
        if len(csv_names) != 1:
            raise ValueError("expected one CSV in fixed monthly ZIP")
        with z.open(csv_names[0]) as f:
            for i, chunk in enumerate(pd.read_csv(f, chunksize=250000, dtype=str)):
                required = {"rent_time", "rent_station", "return_time", "return_station", "rent", "bike_type", "infodate"}
                if not required.issubset(chunk):
                    raise ValueError("unexpected rental schema")
                n_raw += len(chunk)
                t = pd.to_datetime(chunk.rent_time, errors="coerce", format="%Y-%m-%d %H:%M:%S")
                valid_time = t.notna()
                valid_name = chunk.rent_station.notna() & chunk.rent_station.fillna("").str.strip().ne("")
                in_month = t.ge(pd.Timestamp("2026-06-01")) & t.lt(pd.Timestamp("2026-07-01"))
                n_invalid_time += int((~valid_time).sum())
                n_invalid_name += int((valid_time & ~valid_name).sum())
                n_outside += int((valid_time & valid_name & ~in_month).sum())
                valid = valid_time & valid_name & in_month
                d = chunk.loc[valid].copy()
                d["date"] = t[valid].dt.strftime("%Y-%m-%d")
                d["hour"] = t[valid].dt.hour
                d["station_key"] = d.rent_station.map(normalise_name)
                n_date_mismatch += int((d.date != d.infodate).sum())
                rental_counts.update(d.groupby(["station_key", "date", "hour"], sort=False).size().to_dict())
                type_counts.update(d.bike_type.value_counts().to_dict())
                minute_counts.update(t[valid].dt.minute.value_counts().to_dict())
                # A tiny fixed example, not a representative sample for inference.
                if sum(len(x) for x in sample_parts) < 1000:
                    sample_parts.append(d.head(1000)[list(chunk.columns)])
                if (i + 1) % 8 == 0:
                    print(f"Processed {n_raw:,} released rental rows", flush=True)

    hourly = pd.DataFrame([(k[0], k[1], k[2], v) for k, v in rental_counts.items()],
                          columns=["station_key", "date", "hour", "rent_count"])
    if hourly.empty:
        raise ValueError("no valid rentals")
    hourly = safe_merge(hourly, calendar[["date", "is_holiday", "day_type", "weekday_zh"]], "date")
    if hourly._merge.ne("both").any():
        raise ValueError("calendar does not cover all rental dates")
    hourly = hourly.drop(columns="_merge").sort_values(["date", "station_key", "hour"])
    hourly.to_csv(OUT / "station_hourly.csv", index=False, encoding="utf-8-sig")

    daily = hourly.groupby("date", as_index=False).rent_count.sum()
    month_calendar = calendar[calendar.date.between("2026-06-01", "2026-06-30")]
    daily = safe_merge(month_calendar.drop(columns=["holiday_code", "note"]), daily, "date")
    # Missing whole dates are unknown, never imputed as zero.
    if daily.rent_count.isna().any():
        raise ValueError("missing whole rental days; investigate instead of zero-filling")
    daily = daily.drop(columns="_merge")
    daily["day_index"] = range(len(daily))
    daily.to_csv(OUT / "daily_city.csv", index=False, encoding="utf-8-sig")
    sd = hourly.groupby(["station_key", "date", "is_holiday", "day_type"], as_index=False).rent_count.sum()
    sd.to_csv(OUT / "station_daily_observed.csv", index=False, encoding="utf-8-sig")
    active_days = sd.groupby("station_key", as_index=False)["date"].nunique().rename(columns={"date": "active_days"})
    monthly = hourly.groupby("station_key", as_index=False).rent_count.sum()
    monthly = monthly.merge(active_days, on="station_key", how="left", validate="one_to_one")
    if monthly.active_days.isna().any() or (monthly.active_days <= 0).any():
        raise ValueError("invalid active_days computed for stations")
    monthly["average_per_calendar_day"] = monthly.rent_count / len(daily)
    monthly["average_per_active_day"] = monthly.rent_count / monthly.active_days
    monthly = safe_merge(monthly, station, "station_key")
    monthly["matched_supply"] = monthly._merge.eq("both")
    monthly = monthly.drop(columns="_merge")
    monthly["rentals_per_capacity_day"] = monthly.average_per_calendar_day / monthly.capacity
    monthly["rentals_per_capacity_active_day"] = monthly.average_per_active_day / monthly.capacity
    monthly = monthly.sort_values(["rent_count", "station_key"], ascending=[False, True])
    monthly.to_csv(OUT / "station_summary.csv", index=False, encoding="utf-8-sig")
    monthly[~monthly.matched_supply].to_csv(OUT / "unmatched_stations.csv", index=False, encoding="utf-8-sig")
    # Availability stations with no matched rental name are retained for audit.
    station[~station.station_key.isin(monthly.station_key)].to_csv(OUT / "supply_without_rental_match.csv", index=False, encoding="utf-8-sig")
    hm = hourly.groupby(["day_type", "is_holiday", "hour"], as_index=False).rent_count.sum()
    ndays = daily.groupby("day_type").size()
    hm["n_days"] = hm.day_type.map(ndays)
    hm["mean_rentals_per_day"] = hm.rent_count / hm.n_days
    hm.to_csv(OUT / "hourly_city.csv", index=False, encoding="utf-8-sig")
    pd.concat(sample_parts).head(1000).to_csv(OUT / "rental_example_1000.csv", index=False, encoding="utf-8-sig")

    qa = {
        "period": "2026-06-01 to 2026-06-30", "raw_rental_rows": n_raw,
        "valid_rental_rows": int(hourly.rent_count.sum()), "invalid_time": n_invalid_time,
        "invalid_station_name": n_invalid_name, "outside_target_month": n_outside,
        "infodate_disagrees_with_rent_date": n_date_mismatch,
        "calendar_days": len(daily), "rental_station_names": len(monthly),
        "supply_stations": len(station), "matched_station_names": int(monthly.matched_supply.sum()),
        "unmatched_rental_rows": int(monthly.loc[~monthly.matched_supply, "rent_count"].sum()),
        "matched_rental_share": float(monthly.loc[monthly.matched_supply, "rent_count"].sum() / hourly.rent_count.sum()),
        "matched_stations_under_30_active_days": int((monthly.loc[monthly.matched_supply, "active_days"] < len(daily)).sum()),
        "matched_stations_under_20_active_days": int((monthly.loc[monthly.matched_supply, "active_days"] < 20).sum()),
        "bike_category_counts": bike.category.value_counts().to_dict(),
        "dock_category_counts": dock.category.value_counts().to_dict(),
        "bike_type_counts": dict(type_counts), "released_timestamp_minute_counts": dict(minute_counts),
        "duplicate_policy": "Do not remove identical released ride rows: hour-bucket timestamps and absent trip IDs cannot identify duplicate transactions.",
        "join_policy": "NFKC + outer whitespace only; preserve _1/_2 and no fuzzy matching; enforce many_to_one; log unmatched names.",
        "category_policy": "Only ordinal category available; no numeric availability percentages or future stock prediction inferred.",
        "raw_sha256": hashlib.file_digest(archive.open("rb"), "sha256").hexdigest(),
    }
    if qa["valid_rental_rows"] + n_invalid_time + n_invalid_name + n_outside != n_raw:
        raise AssertionError("rental row accounting failed")
    (OUT / "quality_report.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(qa, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    prepare()
