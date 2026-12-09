import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine" / "prototype"))
from freshdb_store import ClosedError, CorruptionError, FreshDBStore  # noqa: E402


class FreshDBStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "sample.fdb"

    def tearDown(self):
        self.temp.cleanup()

    def test_creates_native_file_and_round_trips_records(self):
        with FreshDBStore(self.path) as store:
            store.put("user:1", {"name": "Arafat", "active": True})
            store.put("counter", 7)
            self.assertEqual(store.get("user:1"), {"name": "Arafat", "active": True})
            self.assertEqual(store.get("counter"), 7)
            self.assertEqual(store.sequence, 2)
        self.assertEqual(self.path.read_bytes()[:8], b"FRESHDB1")

    def test_recovers_records_after_close_and_reopen(self):
        store = FreshDBStore(self.path)
        store.put("alpha", [1, 2, 3])
        store.put("beta", "persisted")
        store.close()
        with FreshDBStore(self.path) as reopened:
            self.assertEqual(reopened.get("alpha"), [1, 2, 3])
            self.assertEqual(reopened.get("beta"), "persisted")
            self.assertEqual(reopened.sequence, 2)

    def test_update_replays_latest_value(self):
        with FreshDBStore(self.path) as store:
            store.put("key", "old")
            store.put("key", "new")
        with FreshDBStore(self.path) as reopened:
            self.assertEqual(reopened.get("key"), "new")
            self.assertEqual(reopened.sequence, 2)

    def test_delete_is_persisted(self):
        with FreshDBStore(self.path) as store:
            store.put("key", "value")
            self.assertTrue(store.delete("key"))
            self.assertFalse(store.delete("key"))
        with FreshDBStore(self.path) as reopened:
            self.assertIsNone(reopened.get("key"))
            self.assertEqual(reopened.sequence, 2)

    def test_items_are_sorted(self):
        with FreshDBStore(self.path) as store:
            store.put("z", 1)
            store.put("a", 2)
            self.assertEqual(store.items(), [("a", 2), ("z", 1)])

    def test_recovery_discards_only_a_partial_final_frame(self):
        with FreshDBStore(self.path) as store:
            store.put("safe", "committed")
        valid_size = self.path.stat().st_size
        with self.path.open("ab") as handle:
            handle.write(b"\x00\x00\x00\x10partial")
        with FreshDBStore(self.path) as recovered:
            self.assertEqual(recovered.get("safe"), "committed")
        self.assertEqual(self.path.stat().st_size, valid_size)

    def test_complete_frame_checksum_mismatch_is_not_silently_repaired(self):
        with FreshDBStore(self.path) as store:
            store.put("safe", "committed")
        data = bytearray(self.path.read_bytes())
        data[13] ^= 0x01
        self.path.write_bytes(data)
        with self.assertRaisesRegex(CorruptionError, "checksum mismatch"):
            FreshDBStore(self.path)

    def test_invalid_header_is_rejected(self):
        self.path.write_bytes(b"NOTFDB!!")
        with self.assertRaisesRegex(CorruptionError, "invalid FreshDB file header"):
            FreshDBStore(self.path)

    def test_non_json_value_is_rejected_before_append(self):
        with FreshDBStore(self.path) as store:
            before = self.path.stat().st_size
            with self.assertRaises(TypeError):
                store.put("bad", object())
            self.assertEqual(self.path.stat().st_size, before)
            self.assertEqual(store.sequence, 0)

    def test_invalid_key_is_rejected(self):
        with FreshDBStore(self.path) as store:
            with self.assertRaisesRegex(ValueError, "non-empty string"):
                store.put("", "value")

    def test_operations_after_close_are_rejected(self):
        store = FreshDBStore(self.path)
        store.close()
        with self.assertRaises(ClosedError):
            store.get("anything")


if __name__ == "__main__":
    unittest.main()
