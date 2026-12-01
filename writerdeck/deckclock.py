"""The deck's idea of the date, on a machine with no clock battery or network.

A Raspberry Pi 2 has no real-time clock. Offline, Raspberry Pi OS restarts its
clock from the last time it saved at shutdown, so after the deck has been off
for a week the system date is a week stale, and after a power cut it can be
older than that. Nothing here can fix that; what it can do is refuse to pretend.

Rules:

* The deck keeps an *offset* from the system clock and never sets the system
  clock (that would need root). ``now() = system now + offset``.
* Deck time never runs backwards. If the system clock comes up earlier than the
  last deck time recorded, the offset is raised so time continues from there.
* Every session starts **unconfirmed**. The date is shown with a ``?`` until
  the writer confirms or corrects it, and a journal entry is never created from
  an unconfirmed date.

The retired prototype faced the same problem and chose to number journal entries
rather than date them (see ``fruitjam/magwrite_transport/library.py``, "Dating
is deferred, and deliberately"). The principle is kept -- no fabricated dates
next to a writer's words -- but with a keyboard and a prompt the writer can
simply be asked.
"""

import datetime
import re
import time

# The device did not exist before this; an earlier date is certainly wrong.
FLOOR = datetime.date(2026, 11, 1)


class DeckClock:
    def __init__(self, state, now=time.time, boot=None, trusted=False):
        self.state = state
        self._now = now
        self.boot = boot
        self.trusted = trusted
        self.confirmed = False
        self.suspect = None
        try:
            offset = float(state.get("offset", 0.0))
        except (TypeError, ValueError):
            offset = 0.0
        last = state.get("last_deck")
        if not isinstance(last, (int, float)):
            last = None
        self.offset = offset
        if last is not None and self.epoch() < last:
            self.offset = last - self._now()
            self.suspect = "CLOCK WENT BACKWARDS"
        elif self.today() < FLOOR:
            self.suspect = "CLOCK NOT SET"
        elif last is None:
            self.suspect = "DATE NEVER CONFIRMED"
        # The date was confirmed earlier in this same power-on, and the clock
        # has run without a break since: it is still right. Only a new
        # power-on, with no clock battery to carry the time across, has to ask.
        if boot and self.suspect is None and state.get("confirmed_boot") == boot:
            self.confirmed = True
        # Something that knows the time has set the system clock: a clock
        # chip, a network, or the PC on the other end of the cable. Then the
        # system clock is simply right, any correction kept from the days of
        # guessing would now be wrong, and there is nothing to ask.
        if trusted and datetime.datetime.fromtimestamp(self._now()).date() >= FLOOR:
            self.offset = 0.0
            self.confirmed = True
            self.suspect = None
            self.touch()

    def epoch(self):
        return self._now() + self.offset

    def now(self):
        return datetime.datetime.fromtimestamp(self.epoch())

    def today(self):
        return self.now().date()

    def iso(self):
        return self.today().isoformat()

    def stamp(self):
        return self.now().strftime("%Y%m%d-%H%M%S")

    def label(self):
        """The date as shown to the writer; ``?`` marks it unconfirmed."""
        return self.iso() + ("" if self.confirmed else "?")

    def confirm(self, date=None):
        """Accept ``date`` (default: the current proposal) as today's date."""
        current = self.now()
        if date is not None and date != current.date():
            target = datetime.datetime.combine(date, current.time())
            self.offset += (target - current).total_seconds()
        self.confirmed = True
        self.suspect = None
        if self.boot:
            self.state["confirmed_boot"] = self.boot
        self.touch()

    def touch(self):
        """Record the offset and the latest deck time into the state dict."""
        self.state["offset"] = self.offset
        self.state["last_deck"] = self.epoch()

    def parse(self, text):
        """Parse what the writer typed. Raises ``ValueError`` if it is no date.

        Accepts ``YYYY-MM-DD``, ``YYYYMMDD``, ``MM-DD`` and ``DD``; the short
        forms fill the missing parts from the current proposal. An empty string
        means "the proposal is right".
        """
        text = text.strip()
        base = self.today()
        if not text:
            return base
        if re.fullmatch(r"\d{8}", text):
            parts = [text[:4], text[4:6], text[6:]]
        else:
            parts = [p for p in re.split(r"[-/. ]+", text) if p]
        if not parts or len(parts) > 3 or not all(p.isdigit() for p in parts):
            raise ValueError("not a date")
        numbers = [int(p) for p in parts]
        if len(numbers) == 3:
            year, month, day = numbers
        elif len(numbers) == 2:
            year, (month, day) = base.year, numbers
        else:
            year, month, day = base.year, base.month, numbers[0]
        result = datetime.date(year, month, day)
        if result < FLOOR:
            raise ValueError("before the deck existed")
        return result
