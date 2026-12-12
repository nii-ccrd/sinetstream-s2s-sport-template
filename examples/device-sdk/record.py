"""Offline Sport policy example. Run on the host with a verified SDK kit."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile

kit = Path(sys.argv[1]).resolve()
lock = json.loads(Path(__file__).with_name('sdk.lock.json').read_text())
for name, digest in lock['sha256'].items():
    if hashlib.sha256((kit / name).read_bytes()).hexdigest() != digest:
        raise ValueError('Device SDK SHA-256 mismatch: ' + name)
sys.path.insert(0, str(kit))
from s2s_device import Recorder, MotionStore, SWITCHED, BEGIN, END

# Fixed demonstration with known event labels. Supply a real detector in the Sport.
def jump(seq, utc_ms, values):
    if seq == 30:
        return BEGIN
    if seq == 50:
        return END


class Confirmed:
    def __init__(self):
        self.received = []

    def publish(self, topic, body, qos):
        assert topic.decode() == TOPIC and qos == 1
        self.received.extend(row['v'] for row in json.loads(body) if row['n'] == 'meta/seq')


TOPIC = 's4s/v1/testbench/tracker/v2/00000000-0000-4000-8000-000000000001/0123/periodic'
for detector in (None, jump):
    with tempfile.TemporaryDirectory() as root:
        store = MotionStore(root, TOPIC, 'a' * 24)
        rec = Recorder(store, SWITCHED, segment_detector=detector, pre_ms=100, post_ms=100)
        client = Confirmed()
        for i in range(100):
            rec.record(1710000000000 + 10*i, (i, 2, 2048, 0, 0, 0))
            rec.poll()
            assert not store.ready()
        rec.stop()
        assert not store.status()["unsaved"] and store.pending()
        assert not client.received
        for _ in range(20):
            rec.poll()
            if not store.pending():
                break
            store.upload_once(client)
        expected = list(range(20,61) if detector else range(100))
        assert client.received == expected and not store.pending()
        assert rec.excluded == 100 - len(expected) and not store.dropped
        print('confirmed', store.confirmed, 'excluded', rec.excluded, 'dropped', store.dropped)
