"""Prepare a self-contained example directory using the repository's fixed inputs."""
import json
from datetime import datetime, timezone
from pathlib import Path
import shutil
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)


def read(path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


definition = read("s2s/subscribers/tracker-dashboard/v1/dashboard.json")
tool = {**definition["audiences"]["coach"], "signals": definition["signals"],
        "inputs": definition["inputs"], "id": "tracker-dashboard"}
rows = []
for path, key in [("v1/examples/tracker-fix", "A"), ("v1/examples/tracker-no-fix", "A"),
                  ("v2/examples/imu", "B")]:
    message = read("s4s/tracker/" + path + ".json")
    topic = message["topic"].split("/")
    records = message["payload"]
    assert any(i["profile"] == "/".join(topic[2:5]) and topic[7] in i["message_types"]
               for i in definition["inputs"])
    if key == "B":
        topic[5] = "55a7b401-cac9-40b6-ae9b-46d427f8dfbf"
        topic[6] = "test-02"
    stamp = utc(records[0]["bt"] + records[0].get("t", 0))
    rows.append({"id": str(len(rows)), "observed_at": stamp, "received_at": stamp,
                 "topic": "/".join(topic), "device": topic[5], "entity": topic[6],
                 "boot": records[0]["vs"], "seq": str(next(r["v"] for r in records if r["n"] == "meta/seq")),
                 "records": records})

rows.sort(key=lambda r: r["observed_at"])
start = rows[0]["observed_at"]
finish = utc(datetime.fromisoformat(rows[-1]["observed_at"]).timestamp() + 1)
players = [{"account": key, "display_name": "選手 " + key, "color": color, "entity_type": "tracker",
            "entity": entity, "start": start, "finish": finish}
           for key, entity, color in [("A", "test-01", "#017793"), ("B", "test-02", "#b55428")]]
for name in ["index.html", "subscriber.js"]:
    shutil.copy(here / name, out / name)
(out / "fixed.json").write_text(json.dumps(dict(tool=tool, start=start, finish=finish,
                                               players=players, rows=rows), ensure_ascii=False), encoding="utf-8")
print("Fixed inputs ready:", len(rows), "observations for", len(players), "players")
