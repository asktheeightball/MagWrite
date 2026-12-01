import datetime
import os
import unittest
from unittest import mock

from writerdeck import export, goals, storage
from writerdeck.deckclock import DeckClock
from writerdeck.storage import Library, LibraryError
from writerdeck.tests.helpers import FakeClock, TempDirCase


class AtomicWriteTests(TempDirCase):
    def test_round_trip_and_no_temp_left(self):
        path = os.path.join(self.root, "a.md")
        storage.atomic_write(path, b"hello")
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), b"hello")
        self.assertEqual(os.listdir(self.root), ["a.md"])

    def test_failure_before_rename_leaves_the_old_file_whole(self):
        path = os.path.join(self.root, "a.md")
        storage.atomic_write(path, b"old")
        with mock.patch("writerdeck.storage.os.replace", side_effect=OSError("cut")):
            with self.assertRaises(OSError):
                storage.atomic_write(path, b"new and longer")
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), b"old")

    def test_failure_during_fsync_leaves_the_old_file_whole(self):
        path = os.path.join(self.root, "a.md")
        storage.atomic_write(path, b"old")
        with mock.patch("writerdeck.storage.os.fsync", side_effect=OSError("cut")):
            with self.assertRaises(OSError):
                storage.atomic_write(path, b"new")
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), b"old")

    def test_fsync_happens_before_the_rename(self):
        order = []
        real_fsync, real_replace = os.fsync, os.replace
        with mock.patch("writerdeck.storage.os.fsync",
                        side_effect=lambda fd: (order.append("fsync"), real_fsync(fd))[1]), \
             mock.patch("writerdeck.storage.os.replace",
                        side_effect=lambda a, b: (order.append("replace"), real_replace(a, b))[1]):
            storage.atomic_write(os.path.join(self.root, "a.md"), b"x")
        self.assertEqual(order[:2], ["fsync", "replace"])

    def test_text_codec_round_trips(self):
        for text in ("", "one", "one\n", "one\n\ntwo", "\n", "# h\n\n", "café"):
            self.assertEqual(storage.decode_text(storage.encode_text(text)), text)
        self.assertEqual(storage.decode_text(b"a\r\nb\r\n"), "a\nb")
        raw = b"bad \xff byte\n"
        self.assertEqual(storage.encode_text(storage.decode_text(raw)), raw)


class LibraryTests(TempDirCase):
    def setUp(self):
        super().setUp()
        self.lib = Library(self.root)
        self.lib.ensure()

    def test_documents_are_plain_markdown_files(self):
        doc_id = self.lib.create("Chapter One", "It began.")
        self.assertEqual(doc_id, "Chapter One.md")
        self.assertEqual(self.read("Chapter One.md"), "It began.\n")
        self.assertEqual(self.lib.read(doc_id), "It began.")

    def test_names_are_cleaned_and_unique(self):
        self.assertEqual(storage.clean_name("  My: Draft?.md "), "My Draft")
        with self.assertRaises(LibraryError):
            storage.clean_name("../..")
        with self.assertRaises(LibraryError):
            storage.clean_name("   ")
        self.lib.create("draft")
        with self.assertRaises(LibraryError):
            self.lib.create("Draft")
        self.assertEqual(self.lib.unused_name("draft"), "draft-2")

    def test_paths_cannot_escape_the_root(self):
        for bad in ("../x.md", "a/../../x.md", ".writerdeck/state.md", "x.txt", "/abs.md"):
            with self.assertRaises(LibraryError):
                self.lib.path(bad)

    def test_sections(self):
        self.lib.create("b")
        self.lib.create("a")
        self.lib.write(self.lib.journal_id("2026-12-01"), "entry")
        self.assertEqual([i.title for i in self.lib.list("documents")], ["a", "b"])
        self.assertEqual([i.doc_id for i in self.lib.list("journal")], ["journal/2026-12-01.md"])
        self.assertEqual(self.lib.list("archive"), [])

    def test_rename_archive_restore_carry_history(self):
        doc_id = self.lib.create("draft", "v1")
        self.lib.snapshot(doc_id, "v1", "20261201-090000")
        renamed = self.lib.rename(doc_id, "novel")
        self.assertEqual(renamed, "novel.md")
        self.assertFalse(self.lib.exists(doc_id))
        self.assertEqual(len(self.lib.snapshots(renamed)), 1)
        archived = self.lib.archive(renamed)
        self.assertEqual(archived, "archive/novel.md")
        self.assertEqual(self.lib.list("documents"), [])
        self.assertEqual(len(self.lib.snapshots(archived)), 1)
        self.lib.create("novel", "another")
        with self.assertRaises(LibraryError):
            self.lib.unarchive(archived)
        self.assertEqual(self.lib.archive("novel.md"), "archive/novel-2.md")
        self.assertEqual(self.lib.unarchive(archived), "novel.md")
        self.assertEqual(self.lib.read("novel.md"), "v1")

    def test_rename_refuses_an_existing_name(self):
        self.lib.create("a")
        self.lib.create("b")
        with self.assertRaises(LibraryError):
            self.lib.rename("a.md", "b")
        self.assertTrue(self.lib.exists("a.md"))

    def test_journal_entries_archive_under_their_folder(self):
        doc_id = self.lib.journal_id("2026-12-01")
        self.lib.write(doc_id, "x")
        self.assertEqual(self.lib.archive(doc_id), "archive/journal/2026-12-01.md")
        self.assertEqual([i.doc_id for i in self.lib.list("archive")],
                         ["archive/journal/2026-12-01.md"])

    def test_snapshots_are_sequenced_deduplicated_and_pruned(self):
        doc_id = self.lib.create("d")
        first = self.lib.snapshot(doc_id, "one", "20261201-090000")
        self.assertEqual(first.sequence, 1)
        self.assertIsNone(self.lib.snapshot(doc_id, "one", "20261201-090500"))
        # The clock going backwards does not reorder history.
        second = self.lib.snapshot(doc_id, "two", "20200101-000000", "manual")
        self.assertEqual(second.sequence, 2)
        snaps = self.lib.snapshots(doc_id)
        self.assertEqual([s.sequence for s in snaps], [1, 2])
        self.assertEqual(snaps[1].label, "manual")
        self.assertEqual(self.lib.read_snapshot(snaps[0]), "one")
        for number in range(3, 8):
            self.lib.snapshot(doc_id, "text %d" % number, "20261201-100000", keep=3)
        self.assertEqual([s.sequence for s in self.lib.snapshots(doc_id)], [5, 6, 7])

    def test_snapshot_files_are_plain_markdown_too(self):
        doc_id = self.lib.create("d")
        snap = self.lib.snapshot(doc_id, "words here", "20261201-090000")
        self.assertTrue(snap.path.endswith("000001-20261201-090000.md"))
        with open(snap.path, "rb") as handle:
            self.assertEqual(handle.read(), b"words here\n")

    def test_json_state(self):
        self.assertEqual(self.lib.load_json("state.json"), ({}, True))
        self.lib.save_json("state.json", {"a": 1})
        self.assertEqual(self.lib.load_json("state.json"), ({"a": 1}, True))
        with open(os.path.join(self.lib.state_dir, "state.json"), "wb") as handle:
            handle.write(b'{"a": 1')
        self.assertEqual(self.lib.load_json("state.json"), ({}, False))

    def test_recover_keeps_an_orphaned_temp_file_as_a_snapshot(self):
        doc_id = self.lib.create("d", "saved text")
        tmp = storage.temp_path(self.lib.path(doc_id))
        with open(tmp, "wb") as handle:
            handle.write(b"saved text plus a half-writ")
        notes = self.lib.recover("20261201-090000")
        self.assertFalse(os.path.exists(tmp))
        self.assertEqual(self.lib.read(doc_id), "saved text")
        snaps = self.lib.snapshots(doc_id)
        self.assertEqual([s.label for s in snaps], ["orphan"])
        self.assertEqual(self.lib.read_snapshot(snaps[0]), "saved text plus a half-writ")
        self.assertEqual(len(notes), 1)

    def test_recover_restores_a_zeroed_document_from_history(self):
        doc_id = self.lib.create("d", "real words")
        self.lib.snapshot(doc_id, "real words", "20261201-090000")
        with open(self.lib.path(doc_id), "wb"):
            pass
        notes = self.lib.recover("20261201-091000")
        self.assertEqual(self.lib.read(doc_id), "real words")
        self.assertIn("RESTORED", notes[0])


class GoalsTests(unittest.TestCase):
    def test_net_words_across_documents(self):
        tally = goals.Goals({}, goals.MODE_SESSION, 100)
        tally.open("a", 1000)
        tally.open("b", 50)
        tally.update("a", 1040, "2026-12-01")
        tally.update("b", 60, "2026-12-01")
        tally.update("a", 1030, "2026-12-01")
        self.assertEqual(tally.session, 40)
        self.assertEqual(tally.progress("2026-12-01"), (40, 100))

    def test_daily_tally_persists_and_rolls_by_date(self):
        days = {"2026-12-01": 300}
        tally = goals.Goals(days, goals.MODE_DAILY, 500)
        tally.open("a", 10)
        tally.update("a", 110, "2026-12-01")
        tally.update("a", 150, "2026-12-02")
        self.assertEqual(days, {"2026-12-01": 400, "2026-12-02": 40})
        self.assertEqual(tally.progress("2026-12-02"), (40, 500))
        self.assertEqual(tally.session, 140)

    def test_live_progress_includes_unsaved_words(self):
        tally = goals.Goals({}, goals.MODE_DAILY, 500)
        tally.open("a", 10)
        self.assertEqual(tally.progress("d", "a", 25), (15, 500))
        self.assertEqual(tally.session_words("a", 25), 15)
        self.assertEqual(tally.progress("d", "a", 3), (0, 500))

    def test_opening_a_document_counts_nothing(self):
        tally = goals.Goals({}, goals.MODE_DAILY, 500)
        tally.open("a", 5000)
        tally.update("a", 5000, "d")
        self.assertEqual(tally.session, 0)

    def test_bar_and_parse(self):
        self.assertEqual(goals.bar(0, 100, 10), "..........")
        self.assertEqual(goals.bar(50, 100, 10), "#####.....")
        self.assertEqual(goals.bar(250, 100, 10), "##########")
        self.assertEqual(goals.bar(5, 0, 4), "....")
        self.assertEqual(goals.parse_goal("500"), (500, None))
        self.assertEqual(goals.parse_goal(" 750 S "), (750, goals.MODE_SESSION))
        self.assertEqual(goals.parse_goal("1200 daily"), (1200, goals.MODE_DAILY))
        self.assertEqual(goals.parse_goal("0"), (0, None))
        for bad in ("", "many", "500 x", "-5", "5 d d"):
            with self.assertRaises(ValueError):
                goals.parse_goal(bad)

    def test_rubbish_persisted_data_is_ignored(self):
        tally = goals.Goals({"2026-12-01": "lots"}, "weekly", 500)
        self.assertEqual(tally.days, {})
        self.assertEqual(tally.mode, goals.MODE_DAILY)


class DeckClockTests(unittest.TestCase):
    def test_starts_unconfirmed_and_says_so(self):
        clock = FakeClock()
        deck = DeckClock({}, clock.now)
        self.assertFalse(deck.confirmed)
        self.assertEqual(deck.label(), "2026-12-01?")
        self.assertEqual(deck.suspect, "DATE NEVER CONFIRMED")
        deck.confirm()
        self.assertTrue(deck.confirmed)
        self.assertEqual(deck.label(), "2026-12-01")
        self.assertIsNone(deck.suspect)

    def test_correction_becomes_an_offset_that_persists(self):
        clock = FakeClock()
        state = {}
        deck = DeckClock(state, clock.now)
        deck.confirm(datetime.date(2026, 12, 9))
        self.assertEqual(deck.iso(), "2026-12-09")
        self.assertEqual(deck.stamp(), "20261209-090000")
        clock.advance(86400)
        self.assertEqual(deck.iso(), "2026-12-10")
        again = DeckClock(dict(state), clock.now)
        self.assertEqual(again.iso(), "2026-12-10")
        self.assertFalse(again.confirmed)  # every session asks again

    def test_time_never_runs_backwards(self):
        clock = FakeClock()
        state = {}
        deck = DeckClock(state, clock.now)
        deck.confirm()
        clock.advance(3 * 86400)
        deck.touch()
        # The system clock comes back up a week earlier (card swapped, clock
        # file lost): deck time carries on from where it was.
        clock.wall -= 7 * 86400
        again = DeckClock(dict(state), clock.now)
        self.assertEqual(again.iso(), "2026-12-04")
        self.assertEqual(again.suspect, "CLOCK WENT BACKWARDS")

    def test_an_unset_clock_is_suspect(self):
        clock = FakeClock(datetime.datetime(2026, 1, 1, 12).timestamp())
        deck = DeckClock({}, clock.now)
        self.assertEqual(deck.suspect, "CLOCK NOT SET")

    def test_parse(self):
        deck = DeckClock({}, FakeClock().now)
        self.assertEqual(deck.parse(""), datetime.date(2026, 12, 1))
        self.assertEqual(deck.parse("2026-12-25"), datetime.date(2026, 12, 25))
        self.assertEqual(deck.parse("20270102"), datetime.date(2027, 1, 2))
        self.assertEqual(deck.parse("12/24"), datetime.date(2026, 12, 24))
        self.assertEqual(deck.parse("7"), datetime.date(2026, 12, 7))
        for bad in ("soon", "2026-13-01", "32", "2026-12-01-01", "1999-01-01"):
            with self.assertRaises(ValueError):
                deck.parse(bad)

    def test_corrupt_state_is_tolerated(self):
        deck = DeckClock({"offset": "x", "last_deck": "y"}, FakeClock().now)
        self.assertFalse(deck.confirmed)
        self.assertEqual(deck.iso(), "2026-12-01")

    def test_a_clock_that_was_set_properly_is_believed(self):
        clock = FakeClock()
        # Days of guessing left a correction of a day in the state.
        state = {"offset": 86400.0, "last_deck": clock.now() + 86400.0}
        guessing = DeckClock(dict(state), clock.now)
        self.assertFalse(guessing.confirmed)
        self.assertEqual(guessing.iso(), "2026-12-02")
        # Now the system clock itself has been set right.
        sure = DeckClock(state, clock.now, trusted=True)
        self.assertTrue(sure.confirmed)
        self.assertEqual(sure.offset, 0.0)
        self.assertEqual(sure.iso(), "2026-12-01")               # the system clock, uncorrected
        self.assertEqual(state["offset"], 0.0)                   # and the old correction is gone
        # A clock claimed to be right but plainly unset is not believed.
        import datetime
        unset = DeckClock({}, lambda: datetime.datetime(2020, 1, 1).timestamp(), trusted=True)
        self.assertFalse(unset.confirmed)

    def test_the_date_is_asked_once_a_power_on(self):
        clock = FakeClock()
        state = {}
        deck = DeckClock(state, clock.now, boot="boot-one")
        self.assertFalse(deck.confirmed)                  # a new power-on asks
        deck.confirm()
        # The shell is left and started again without a power cycle.
        again = DeckClock(state, clock.now, boot="boot-one")
        self.assertTrue(again.confirmed)
        self.assertEqual(again.label(), again.iso())      # no question mark
        # After a power cycle the clock cannot be trusted, and it asks.
        later = DeckClock(state, clock.now, boot="boot-two")
        self.assertFalse(later.confirmed)
        # Without a boot id (a PC, the tests) nothing is ever assumed.
        self.assertFalse(DeckClock(state, clock.now).confirmed)
        unset = DeckClock({"confirmed_boot": "b"}, clock.now, boot="b")
        self.assertFalse(unset.confirmed)                 # never confirmed at all


class ExportTests(TempDirCase):
    def setUp(self):
        super().setUp()
        self.lib = Library(os.path.join(self.root, "writing"))
        self.lib.ensure()
        self.lib.create("novel", "chapter text")
        self.lib.write(self.lib.journal_id("2026-12-01"), "dear diary")
        self.lib.snapshot("novel.md", "older", "20261201-090000")
        self.lib.archive(self.lib.create("old", "shelved"))
        self.stick = os.path.join(self.root, "stick")
        os.makedirs(self.stick)

    def tree(self, top):
        found = []
        for directory, _subdirs, names in os.walk(top):
            for name in names:
                found.append(os.path.relpath(os.path.join(directory, name), top).replace(os.sep, "/"))
        return sorted(found)

    def test_copy_library_copies_documents_only(self):
        target = os.path.join(self.stick, "out")
        self.assertEqual(export.copy_library(self.lib.root, target), 3)
        self.assertEqual(self.tree(target),
                         ["archive/old.md", "journal/2026-12-01.md", "novel.md"])
        with open(os.path.join(target, "novel.md"), "rb") as handle:
            self.assertEqual(handle.read(), b"chapter text\n")

    def test_copy_library_can_include_history(self):
        target = os.path.join(self.stick, "out")
        self.assertEqual(export.copy_library(self.lib.root, target, include_history=True), 4)
        self.assertIn("history/novel/000001-20261201-090000.md", self.tree(target))

    def test_copy_never_overwrites_an_earlier_export(self):
        first = export.unused_destination(self.stick, "20261201-090000")
        export.copy_library(self.lib.root, first)
        second = export.unused_destination(self.stick, "20261201-090000")
        self.assertNotEqual(first, second)
        with self.assertRaises(export.ExportError):
            export.copy_library(self.lib.root, first)

    def fixture(self, mounts="", disks=None):
        proc = os.path.join(self.root, "mounts")
        with open(proc, "w", encoding="utf-8") as handle:
            handle.write(mounts)
        sys_block = os.path.join(self.root, "sysblock")
        os.makedirs(os.path.join(sys_block, "mmcblk0", "mmcblk0p1"), exist_ok=True)
        for disk, parts in (disks or {}).items():
            os.makedirs(os.path.join(sys_block, disk, "queue"), exist_ok=True)
            for part in parts:
                os.makedirs(os.path.join(sys_block, disk, part), exist_ok=True)
        return proc, sys_block

    def test_no_stick_is_a_clear_error(self):
        proc, sys_block = self.fixture("/dev/mmcblk0p2 / ext4 rw 0 0\n")
        calls = []
        stick = export.UsbStick(run=lambda c: calls.append(c) or True,
                                proc_mounts=proc, sys_block=sys_block)
        with self.assertRaises(export.ExportError) as caught:
            export.export_to_usb(self.lib.root, "20261201-090000", stick)
        self.assertIn("NO USB STICK FOUND", str(caught.exception))
        self.assertEqual(calls, [])

    def test_an_already_mounted_stick_is_used_and_left_mounted(self):
        mount = self.stick.replace(" ", "\\040")
        proc, sys_block = self.fixture("/dev/mmcblk0p2 / ext4 rw 0 0\n/dev/sda1 %s vfat rw 0 0\n" % mount,
                                       {"sda": ["sda1"]})
        calls = []
        stick = export.UsbStick(run=lambda c: calls.append(c) or True,
                                proc_mounts=proc, sys_block=sys_block)
        message = export.export_to_usb(self.lib.root, "20261201-090000", stick)
        self.assertIn("EXPORTED 3 FILES", message)
        self.assertIn("STILL MOUNTED", message)
        self.assertEqual(calls, [])
        self.assertEqual(self.tree(os.path.join(self.stick, "magwrite-export", "20261201-090000")),
                         ["archive/old.md", "journal/2026-12-01.md", "novel.md"])

    def test_an_unmounted_stick_is_mounted_then_unmounted(self):
        proc, sys_block = self.fixture("", {"sda": ["sda1"]})
        calls = []
        stick = export.UsbStick(run=lambda c: calls.append(c) or True,
                                proc_mounts=proc, sys_block=sys_block,
                                mount_point=self.stick)
        message = export.export_to_usb(self.lib.root, "20261201-090000", stick)
        self.assertIn("SAFE TO REMOVE", message)
        self.assertEqual(calls[0], ["sudo", "-n", "mkdir", "-p", self.stick])
        self.assertEqual(calls[1][:3], ["sudo", "-n", "mount"])
        self.assertEqual(calls[1][-2:], ["/dev/sda1", self.stick])
        self.assertEqual(calls[-1], ["sudo", "-n", "umount", self.stick])

    def test_mount_refused_is_a_clear_error(self):
        proc, sys_block = self.fixture("", {"sda": []})
        stick = export.UsbStick(run=lambda c: False, proc_mounts=proc, sys_block=sys_block)
        with self.assertRaises(export.ExportError) as caught:
            stick.acquire()
        self.assertIn("SUDO REFUSED", str(caught.exception))
        self.assertEqual(export.usb_partitions(sys_block), ["/dev/sda"])

    def test_a_read_only_stick_is_a_clear_error(self):
        proc, sys_block = self.fixture("/dev/sda1 /media/x vfat ro 0 0\n")
        stick = export.UsbStick(run=lambda c: True, proc_mounts=proc,
                                sys_block=sys_block, writable=lambda p: False)
        with self.assertRaises(export.ExportError) as caught:
            stick.acquire()
        self.assertIn("NOT WRITABLE", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
