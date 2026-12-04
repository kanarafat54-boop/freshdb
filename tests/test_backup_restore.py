import hashlib, json, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import backup
import restore_verify

class BackupRestoreSafetyTests(unittest.TestCase):
    def test_backup_checksum_reads_file_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "backup.dump"
            path.write_bytes(b"freshdb backup bytes")
            self.assertEqual(backup.sha256_file(path), hashlib.sha256(b"freshdb backup bytes").hexdigest())

    def test_restore_checksum_reads_file_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "backup.dump"
            path.write_bytes(b"freshdb backup bytes")
            self.assertEqual(restore_verify.sha256_file(path), hashlib.sha256(b"freshdb backup bytes").hexdigest())

    def test_restore_target_must_use_isolated_prefix(self):
        for name in ("postgres", "freshdb_dev", "prod_freshdb", "freshdb_restore_bad-name"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                restore_verify.validate_target_database(name, "freshdb_dev")

    def test_restore_target_must_not_equal_source(self):
        with self.assertRaisesRegex(ValueError, "must not be the source"):
            restore_verify.validate_target_database("freshdb_restore_dev", "freshdb_restore_dev")

    def test_restore_target_accepts_isolated_name(self):
        restore_verify.validate_target_database("freshdb_restore_verify", "freshdb_dev")

    def test_restore_rejects_modified_archive_before_database_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "freshdb_reference.dump"
            manifest = Path(directory) / "freshdb_reference.dump.json"
            archive.write_bytes(b"changed")
            manifest.write_text(json.dumps({"format":"postgresql-custom","database":"freshdb_dev","archive":archive.name,"sha256":"0"*64}))
            with patch.dict("os.environ", {"PGDATABASE":"freshdb_dev"}, clear=False):
                with patch.object(restore_verify, "run") as command:
                    with self.assertRaisesRegex(ValueError, "SHA-256"):
                        restore_verify.verify_restore(archive, manifest, "freshdb_restore_verify")
                    command.assert_not_called()

if __name__ == "__main__": unittest.main()
