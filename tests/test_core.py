from pathlib import Path
from collections import Counter
import importlib.util,json,unittest
import pandas as pd
import numpy as np
from scipy import stats

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("prep",ROOT/"src/01_prepare.py")
prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.stations=pd.read_csv(ROOT/"data/raw/bike_availability.csv",dtype={"stop_id":str})

    def test_normal_data(self): prep.validate_stations(self.stations)

    def test_duplicate_id_stops_analysis(self):
        bad=pd.concat([self.stations,self.stations.head(1)],ignore_index=True)
        with self.assertRaisesRegex(ValueError,"duplicate"): prep.validate_stations(bad)

    def test_empty_table_rejected(self):
        with self.assertRaisesRegex(ValueError,"empty"): prep.validate_stations(self.stations.head(0))

    def test_illegal_capacity_rejected(self):
        bad=self.stations.head(1).copy();bad.loc[0,"capacity"]=0
        with self.assertRaisesRegex(ValueError,"positive"): prep.validate_stations(bad)

    def test_many_to_one_merge_guard(self):
        with self.assertRaisesRegex(ValueError,"nonunique"):
            prep.safe_merge(pd.DataFrame({"k":["a"]}),pd.DataFrame({"k":["a","a"]}),"k")

    def test_station_suffix_preserved(self):
        self.assertEqual(prep.normalise_name("  Ａ站_1  "),"A站_1")
        self.assertNotEqual(prep.normalise_name("站_1"),prep.normalise_name("站_2"))

    def test_known_count_and_rounded_times(self):
        # Identical released observations can be different real rides.
        d=pd.DataFrame({"station":["A","A","B","A"],"hour":[12,12,12,13]})
        expected=Counter(zip(d.station,d.hour))
        actual=d.groupby(["station","hour"]).size().to_dict()
        self.assertEqual(actual,dict(expected));self.assertEqual(actual[("A",12)],2)

    def test_full_data_conservation(self):
        qa=json.loads((ROOT/"data/processed/quality_report.json").read_text())
        d=pd.read_csv(ROOT/"data/processed/daily_city.csv")
        s=pd.read_csv(ROOT/"data/processed/station_summary.csv")
        self.assertEqual(int(d.rent_count.sum()),qa["valid_rental_rows"])
        self.assertEqual(int(s.rent_count.sum()),qa["valid_rental_rows"])
        self.assertEqual(len(d),30)

    def test_calendar_is_actual_second_source(self):
        d=pd.read_csv(ROOT/"data/processed/daily_city.csv")
        self.assertEqual(int(d.loc[d.date.eq("2026-06-19"),"is_holiday"].iloc[0]),1)
        self.assertEqual(int(d.is_holiday.sum()),9)

    def test_R_welch_matches_independent_python(self):
        d=pd.read_csv(ROOT/"data/processed/daily_city.csv")
        x=d.loc[d.is_holiday.eq(1),"rent_count"].to_numpy()
        y=d.loc[d.is_holiday.eq(0),"rent_count"].to_numpy()
        r=pd.read_csv(ROOT/"results/welch_test.csv").iloc[0]
        test=stats.ttest_ind(x,y,equal_var=False)
        self.assertAlmostEqual(test.statistic,r.t,places=9)
        self.assertAlmostEqual(test.pvalue,r.p_value,places=10)
        se=np.sqrt(x.var(ddof=1)/len(x)+y.var(ddof=1)/len(y))
        half=stats.t.ppf(.975,r.df)*se
        self.assertAlmostEqual((x.mean()-y.mean())-half,r.confidence_low,places=5)

    def test_R_station_test_matches_independent_python(self):
        s=pd.read_csv(ROOT/"data/processed/station_summary.csv")
        s=s[s.matched_supply.eq(True)]
        high=s.loc[s.bike_category.eq("高"),"rentals_per_capacity_day"]
        med=s.loc[s.bike_category.eq("中"),"rentals_per_capacity_day"]
        r=pd.read_csv(ROOT/"results/station_test.csv").iloc[0]
        t=stats.mannwhitneyu(high,med,alternative="two-sided",method="asymptotic",use_continuity=True)
        self.assertAlmostEqual(t.statistic,r.W,places=6)
        self.assertAlmostEqual(t.pvalue,r.p_value,places=10)

    def test_unknown_category_rejected(self):
        bad=self.stations.head(1).copy();bad.loc[0,"category"]="極低"
        with self.assertRaisesRegex(ValueError,"unknown category"): prep.validate_stations(bad)

    def test_out_of_bounds_coordinates_rejected(self):
        bad=self.stations.head(1).copy();bad.loc[0,"latitude"]=35.0
        with self.assertRaisesRegex(ValueError,"coordinates outside"): prep.validate_stations(bad)

    def test_blank_name_and_nonnumeric_capacity_rejected(self):
        bad_name=self.stations.head(1).copy();bad_name.loc[0,"stop_name"]="   "
        with self.assertRaisesRegex(ValueError,"blank station name"): prep.validate_stations(bad_name)
        bad_cap=self.stations.head(1).copy();bad_cap["capacity"]=bad_cap["capacity"].astype(object);bad_cap.loc[0,"capacity"]="N/A"
        with self.assertRaisesRegex(ValueError,"capacity must be positive"): prep.validate_stations(bad_cap)

    def test_skill_checker_cli_normal_and_rejected(self):
        import subprocess, sys, tempfile
        checker = ROOT / "src/check_quality.py"
        with tempfile.TemporaryDirectory() as tmp:
            out_ok = Path(tmp) / "ok.json"
            p_ok = subprocess.run([sys.executable, str(checker), str(ROOT/"data/raw/bike_availability.csv"), "--output", str(out_ok)], capture_output=True, text=True)
            self.assertEqual(p_ok.returncode, 0)
            self.assertEqual(json.loads(out_ok.read_text(encoding="utf-8"))["status"], "pass")
            out_bad = Path(tmp) / "bad.json"
            p_bad = subprocess.run([sys.executable, str(checker), str(ROOT/"docs/skill_runs/duplicate_id_input.csv"), "--output", str(out_bad)], capture_output=True, text=True)
            self.assertEqual(p_bad.returncode, 2)
            self.assertEqual(json.loads(out_bad.read_text(encoding="utf-8"))["status"], "rejected")

    def test_active_days_column_and_sensitivity_match(self):
        s=pd.read_csv(ROOT/"data/processed/station_summary.csv")
        self.assertIn("active_days", s.columns)
        self.assertTrue(s.active_days.between(1, 30).all())
        m=s[s.matched_supply.eq(True)]
        self.assertTrue((m.rentals_per_capacity_active_day >= m.rentals_per_capacity_day - 1e-12).all())
        shude=m.loc[m.station_key.eq("樹德公園")].iloc[0]
        self.assertEqual(int(shude.active_days), 14)
        self.assertAlmostEqual(shude.rentals_per_capacity_day, 1.5738, places=3)
        self.assertAlmostEqual(shude.rentals_per_capacity_active_day, 3.3724, places=3)
        high=m.loc[m.bike_category.eq("高"),"rentals_per_capacity_active_day"]
        med=m.loc[m.bike_category.eq("中"),"rentals_per_capacity_active_day"]
        r=pd.read_csv(ROOT/"results/station_test_active_days.csv").iloc[0]
        t=stats.mannwhitneyu(high,med,alternative="two-sided",method="asymptotic",use_continuity=True)
        self.assertAlmostEqual(t.statistic,r.W,places=6)
        self.assertAlmostEqual(t.pvalue,r.p_value,places=10)

if __name__=="__main__": unittest.main(verbosity=2)
