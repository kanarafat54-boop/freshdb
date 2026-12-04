import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from migrate import discover_migrations, validate_history  # noqa: E402


class MigrationDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, content="SELECT 1;\n"):
        (self.directory / name).write_text(content, encoding="utf-8")

    def test_migrations_are_sorted_by_numeric_version(self):
        self.write("0010_add_second.sql")
        self.write("0002_add_first.sql")
        self.write(".gitkeep", "")
        result = discover_migrations(self.directory)
        self.assertEqual([item.version for item in result], [2, 10])

    def test_checksum_is_sha256_of_exact_file_bytes(self):
        body = "CREATE TABLE sample (id INTEGER);\n"
        self.write("0001_create_sample.sql", body)
        result = discover_migrations(self.directory)
        self.assertEqual(result[0].checksum, hashlib.sha256(body.encode()).hexdigest())

    def test_invalid_sql_filename_is_rejected(self):
        self.write("first-migration.sql")
        with self.assertRaisesRegex(ValueError, "Invalid migration filename"):
            discover_migrations(self.directory)

    def test_duplicate_versions_are_rejected(self):
        self.write("0001_create_first.sql")
        self.write("0001_create_second.sql")
        with self.assertRaisesRegex(ValueError, "Duplicate migration version"):
            discover_migrations(self.directory)


class MigrationHistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.path = self.directory / "0001_create_probe.sql"
        self.path.write_text("CREATE TABLE probe (id INTEGER);\n", encoding="utf-8")
        self.migrations = discover_migrations(self.directory)
        item = self.migrations[0]
        self.row = (item.version, item.migration_id, item.filename, item.checksum)

    def tearDown(self):
        self.temp.cleanup()

    def test_matching_history_is_accepted(self):
        self.assertEqual(validate_history(self.migrations, [self.row]), [])

    def test_changed_applied_file_is_rejected(self):
        self.path.write_text("CREATE TABLE probe (id BIGINT);\n", encoding="utf-8")
        changed = discover_migrations(self.directory)
        with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
            validate_history(changed, [self.row])

    def test_deleted_applied_file_is_rejected(self):
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "is missing from the repository"):
            validate_history([], [self.row])

    def test_older_pending_migration_is_rejected(self):
        self.path.rename(self.directory / "0002_older_pending.sql")
        self.path = self.directory / "0002_older_pending.sql"
        self.path.write_text("CREATE TABLE probe (id INTEGER);\n", encoding="utf-8")
        later = self.directory / "0003_already_applied.sql"
        later.write_text("CREATE TABLE later_probe (id INTEGER);\n", encoding="utf-8")
        migrations = discover_migrations(self.directory)
        applied = next(item for item in migrations if item.version == 3)
        history = [(applied.version, applied.migration_id, applied.filename, applied.checksum)]
        with self.assertRaisesRegex(ValueError, "Pending migration versions"):
            validate_history(migrations, history)


if __name__ == "__main__":
    unittest.main()
