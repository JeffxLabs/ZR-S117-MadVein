import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_mad_vein


class PublishMadVeinTests(unittest.TestCase):
    def test_publish_rounds_and_best_merge(self):
        sample = {
            "activityId": "12005",
            "stage": 5,
            "capturedAtMs": 1796414437535,
            "server": "117",
            "groupServers": ["117", "114", "119"],
            "masterServers": ["117", "114"],
            "allianceRounds": [
                {
                    "round": 1,
                    "myRank": 2,
                    "myRankScore": 90000,
                    "rankSize": 2,
                    "rows": [
                        {
                            "rank": 1, "score": 120000, "serverId": "114",
                            "allianceId": "7701", "allianceTag": "lvl", "allianceName": "Sabbath", "leaderName": "Tony"
                        },
                        {
                            "rank": 2, "score": 90000, "serverId": "117",
                            "allianceId": "9901", "allianceTag": "P2MP", "allianceName": "Prime Two", "leaderName": "Jeff"
                        },
                    ],
                },
                {
                    "round": 2,
                    "myRank": 1,
                    "myRankScore": 150000,
                    "rankSize": 2,
                    "rows": [
                        {
                            "rank": 1, "score": 150000, "serverId": "117",
                            "allianceId": "9901", "allianceTag": "P2MP", "allianceName": "Prime Two", "leaderName": "Jeff"
                        },
                    ],
                },
            ],
            "personalRounds": [
                {
                    "round": 1,
                    "myRank": 5,
                    "myRankScore": 45000,
                    "rankSize": 100,
                    "rows": [
                        {
                            "rank": 5, "score": 45000, "serverId": "117",
                            "playerId": "157173571701", "playerName": "Jeff", "playerLevel": 35,
                            "totalAbility": 200000000, "killCount": 500, "likes": 9,
                            "allianceId": "9901", "allianceTag": "P2MP", "allianceName": "Prime Two"
                        }
                    ],
                },
                {
                    "round": 2,
                    "myRank": 2,
                    "myRankScore": 88000,
                    "rankSize": 100,
                    "rows": [
                        {
                            "rank": 2, "score": 88000, "serverId": "117",
                            "playerId": "157173571701", "playerName": "Jeff", "playerLevel": 35,
                            "totalAbility": 200000000, "killCount": 600, "likes": 12,
                            "allianceId": "9901", "allianceTag": "P2MP", "allianceName": "Prime Two"
                        }
                    ],
                },
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            payload = publish_mad_vein.publish_capture(sample, event_date="2026-12-05", base_dir=root)
            self.assertEqual(payload["event_id"], "2026-12-05-s117-mad-vein")
            self.assertEqual(payload["alliance_rows"], 3)
            self.assertEqual(payload["personal_rows"], 2)
            self.assertEqual(payload["unique_alliances"], 2)
            self.assertEqual(payload["unique_players"], 1)
            # Best round picks round 2 rank=1 for P2MP and round 2 rank=2 for Jeff
            p2mp = next(a for a in payload["best_alliances"] if a["alliance_id"] == "9901")
            self.assertEqual(p2mp["rank"], 1)
            self.assertEqual(p2mp["round1_rank"], 2)
            self.assertEqual(p2mp["round2_rank"], 1)
            self.assertEqual(payload["best_personal"][0]["rank"], 2)
            self.assertEqual(payload["best_personal"][0]["score"], 88000)

            ev_dir = root / "events" / "2026-12-05-s117-mad-vein"
            self.assertTrue((ev_dir / "event.json").exists())
            self.assertTrue((ev_dir / "event_data.js").exists())
            self.assertTrue((ev_dir / "personal_rankings.csv").exists())
            self.assertTrue((ev_dir / "alliance_rankings.csv").exists())
            self.assertTrue((root / "events" / "manifest.json").exists())
            latest = json.loads((root / "data" / "latest.json").read_text())
            self.assertEqual(latest["event_id"], "2026-12-05-s117-mad-vein")


if __name__ == "__main__":
    unittest.main()
