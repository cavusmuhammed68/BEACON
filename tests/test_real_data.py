"""Live DNO feeds (normalisation, time zones, data-quality filters) and historic archives."""
import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from beacon import create_app
from beacon.services import historic_outages as historic
from beacon.services import live_outages as live

NPG, UKPN, NGED = live.SOURCES


class TimeTests(unittest.TestCase):
    def test_uk_winter_time_is_utc(self):
        self.assertEqual(live.parse_time("2026-12-02T09:00:00").hour, 9)

    def test_uk_summer_time_is_one_hour_ahead(self):
        self.assertEqual(live.parse_time("2026-07-01T09:00:00").hour, 8)

    def test_offsets_and_placeholders(self):
        self.assertEqual(live.parse_time("2026-12-02T09:00:00+00:00").hour, 9)
        self.assertIsNone(live.parse_time("0001-01-01T00:00:00"))
        self.assertIsNone(live.parse_time(""))


class NormaliseTests(unittest.TestCase):
    def test_npg_skips_unstarted_planned_work(self):
        rows = [
            {"reference": "A", "lat": 54.9, "lng": -1.6, "incidentstatus": 6, "natureofoutage": "Localised Fault",
             "totalconfirmedpowercut": 0, "totalpredictedpowercut": 40, "loggedtime": "2026-12-02T10:00:00+00:00", "area": "North East"},
            {"reference": "B", "lat": 54.9, "lng": -1.6, "incidentstatus": 4, "natureofoutage": "Planned Work on System",
             "totalconfirmedpowercut": 5, "loggedtime": "2026-12-02T23:00:00+00:00"},
        ]
        out = live.normalise_npg(NPG, rows)
        self.assertEqual([r["ref"] for r in out], ["A"])
        self.assertEqual(out[0]["customers"], 40)
        self.assertFalse(out[0]["planned"])

    def test_ukpn_skips_restored(self):
        rows = [
            {"incidentreference": "X", "powercuttype": "Unplanned", "nocustomeraffected": 12, "receiveddate": "2026-12-02T08:00:00",
             "geopoint": {"lat": 51.5, "lon": -0.1}},
            {"incidentreference": "Y", "powercuttype": "Restored", "restoreddatetime": "2026-12-02T09:00:00",
             "geopoint": {"lat": 51.5, "lon": -0.1}},
        ]
        self.assertEqual([r["ref"] for r in live.normalise_ukpn(UKPN, rows)], ["X"])

    def test_nged_reads_csv_columns(self):
        rows = [{"Incident ID": "N1", "Location Latitude": "52.1", "Location Longitude": "-2.2", "Confirmed Off": "3",
                 "Predicted Off": "9", "Planned": "false", "Status": "In Progress", "Start Time": "2026-12-02T11:00:00"}]
        out = live.normalise_nged(NGED, rows)
        self.assertEqual(out[0]["customers"], 9)


class SummaryTests(unittest.TestCase):
    def test_filters_and_thresholds(self):
        now = datetime(2026, 12, 2, 14, 0, tzinfo=timezone.utc)
        base = {"source": "npg", "dno": "Northern Powergrid", "lat": 54.9, "lon": -1.6, "planned": False,
                "status": "In progress", "category": "", "region": "", "etr": None}
        records = [
            dict(base, ref="short", customers=10, start="2026-12-02T13:30:00+00:00"),
            dict(base, ref="long", customers=20, start="2026-12-02T06:00:00+00:00"),
            dict(base, ref="nobody", customers=0, start="2026-12-02T06:00:00+00:00"),
            dict(base, ref="stale", customers=5, start="2026-11-01T06:00:00+00:00"),
        ]
        s = live.summarise(records, now)["summary"]
        self.assertEqual(s["unplanned"], 2)
        self.assertEqual(s["customers_off"], 30)
        self.assertEqual((s["over_1h"], s["over_6h"]), (1, 1))
        self.assertEqual((s["excluded_no_customers"], s["excluded_stale"]), (1, 1))


class HistoricTests(unittest.TestCase):
    def _write(self, folder, name, header, rows, delimiter=","):
        path = Path(folder) / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, delimiter=delimiter)
            writer.writerow(header)
            writer.writerows(rows)
        return path

    def test_enwl_format_weighted_by_customers(self):
        with tempfile.TemporaryDirectory() as folder:
            header = ["incident_duration", "exceptional_event_id", "customer_affected", "incident_date_time",
                      "restoration_date_time", "total_customer_minutes_lost", "direct_cause_category"]
            rows = [["30", "", "100", "2021-11-26T18:00:00", "2021-11-26T18:30:00", "3000", "Weather"],
                    ["600", "ARWEN", "300", "2021-11-26T19:00:00", "2021-11-27T05:00:00", "180000", "Weather"]]
            self._write(folder, "a.csv", header, rows, delimiter=";")
            stats = historic.analyse_folder(Path(folder))[0]
            self.assertEqual(stats["kind"], "enwl")
            self.assertAlmostEqual(stats["share_over"]["1"], 0.75)
            self.assertAlmostEqual(stats["share_over"]["24"], 0.0)
            self.assertEqual(stats["events"][0]["id"], "ARWEN")

    def test_ukpn_format_and_unknown_files(self):
        with tempfile.TemporaryDirectory() as folder:
            self._write(folder, "iis.csv", ["incident_reference", "start_date_time", "end_date_time", "customers_restored", "ee_coding"],
                        [["1", "2024-01-01T10:00:00", "2024-01-01T17:00:00", "50", ""]])
            self._write(folder, "other.csv", ["foo", "bar"], [["1", "2"]])
            results = historic.analyse_folder(Path(folder))
            self.assertEqual([r["kind"] for r in results], ["ukpn"])
            self.assertAlmostEqual(results[0]["share_over"]["6"], 1.0)


class PortalExportTests(unittest.TestCase):
    """Files saved with the portals' Export button: labels, semicolons, a doubled BOM."""

    def _write_raw(self, folder, name, text):
        path = Path(folder) / name
        path.write_text(text, encoding="utf-8-sig")
        return path

    def test_enwl_labels_with_double_bom(self):
        header = ("\ufeffIncident Duration;Exceptional Event ID;Network_type;Customer Affected;Direct Cause Category;"
                  "Incident Date-time;Restoration Date-time;Total Customer Minutes Lost")
        rows = ["120;;HV;200;Weather;2021-11-26T18:00:00+00:00;2021-11-26T20:00:00+00:00;24000",
                "1500;EE-ARWEN;HV;100;Weather;2021-11-26T19:00:00+00:00;2021-11-27T20:00:00+00:00;150000"]
        with tempfile.TemporaryDirectory() as folder:
            self._write_raw(folder, "unplanned-outages.csv", header + "\r\n" + "\r\n".join(rows) + "\r\n")
            stats = historic.analyse_folder(Path(folder))[0]
            self.assertEqual(stats["kind"], "enwl")
            self.assertAlmostEqual(stats["share_over"]["1"], 1.0)
            self.assertAlmostEqual(stats["share_over"]["24"], 1 / 3, places=3)
            self.assertEqual(stats["events"][0]["id"], "EE-ARWEN")

    def test_ukpn_labels_and_yes_no_flags(self):
        header = ("Incident Reference;Restoration Stage;Start Date and Time;End Date and Time;"
                  "Number of Customers Restored;Cause Code;Exceptional Event?")
        rows = ["1;1;2024-01-02T10:00:00+00:00;2024-01-02T10:30:00+00:00;40;W;No",
                "2;1;2024-01-02T11:00:00+00:00;2024-01-03T11:00:00+00:00;60;W;Yes"]
        with tempfile.TemporaryDirectory() as folder:
            self._write_raw(folder, "ukpn-iis.csv", header + "\n" + "\n".join(rows) + "\n")
            stats = historic.analyse_folder(Path(folder))[0]
            self.assertEqual(stats["kind"], "ukpn")
            self.assertAlmostEqual(stats["share_over"]["6"], 0.6)
            self.assertEqual([e["id"] for e in stats["events"]], ["Exceptional event, 2024-01-02"])

    def test_spen_labels_and_live_feeds_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            self._write_raw(folder, "all-hv-faults-spd-spm.csv",
                            "Master Job Ref;Date/Time of Incidents;Main Cause Category;Customers Interrupted\n"
                            "J1;2023-02-01T03:00:00+00:00;Weather;120\n")
            self._write_raw(folder, "live-power-cuts-data.csv", "reference;incidentid;lat;lng\nA;B;54;-1\n")
            results = historic.analyse_folder(Path(folder))
            self.assertEqual([r["kind"] for r in results], ["spen"])
            self.assertFalse(results[0]["has_durations"])
            self.assertEqual(results[0]["causes"][0][0], "Weather")


class PageTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("test").test_client()

    def test_real_data_page_uses_real_snapshot(self):
        html = self.client.get("/real-data/").get_data(as_text=True)
        self.assertIn("Real UK data", html)
        self.assertIn("Northern Powergrid", html)
        self.assertIn('id="live-data"', html)
        self.assertIn("CC BY 4.0", html)

    def test_live_api(self):
        data = self.client.get("/api/live-outages").get_json()
        self.assertIn("summary", data)
        self.assertEqual({s["key"] for s in data["sources"]}, {"npg", "ukpn", "nged"})


if __name__ == "__main__":
    unittest.main()
