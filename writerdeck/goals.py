"""Word goals: session and daily tallies of *net* words written.

Pure. A tally moves by the change in a document's word count each time the
count is reported, so deleting words takes them back off and switching between
documents needs no special handling. Daily tallies are keyed by the deck date
(see ``deckclock``) and persist in the state file.
"""

MODE_SESSION = "session"
MODE_DAILY = "daily"
MODES = (MODE_SESSION, MODE_DAILY)
KEEP_DAYS = 400


class Goals:
    def __init__(self, days=None, mode=MODE_DAILY, target=500):
        self.days = days if isinstance(days, dict) else {}
        for key in list(self.days):
            if not isinstance(self.days[key], int):
                del self.days[key]
        self.mode = mode if mode in MODES else MODE_DAILY
        self.target = max(0, int(target))
        self.session = 0
        self._last = {}

    def open(self, doc_id, count):
        """Set the baseline for a document without counting its words."""
        self._last[doc_id] = count

    def update(self, doc_id, count, day):
        """Report a document's current word count on deck date ``day``."""
        last = self._last.get(doc_id)
        self._last[doc_id] = count
        if last is None or count == last:
            return 0
        delta = count - last
        self.session += delta
        self.days[day] = self.days.get(day, 0) + delta
        if len(self.days) > KEEP_DAYS:
            for key in sorted(self.days)[:len(self.days) - KEEP_DAYS]:
                del self.days[key]
        return delta

    def rename(self, old, new):
        if old in self._last:
            self._last[new] = self._last.pop(old)

    def pending(self, doc_id, count):
        """Words written in ``doc_id`` since its count was last reported."""
        last = self._last.get(doc_id)
        return 0 if last is None or count is None else count - last

    def session_words(self, doc_id=None, count=None):
        return self.session + self.pending(doc_id, count)

    def today(self, day, doc_id=None, count=None):
        return self.days.get(day, 0) + self.pending(doc_id, count)

    def progress(self, day, doc_id=None, count=None):
        """Return ``(done, target)`` for the active mode; ``done`` is >= 0.

        Pass the open document and its live count to include words typed since
        the last save, so the status line moves as the writer types.
        """
        if self.mode == MODE_SESSION:
            done = self.session_words(doc_id, count)
        else:
            done = self.today(day, doc_id, count)
        return max(0, done), self.target

    def set(self, target, mode=None):
        self.target = max(0, int(target))
        if mode in MODES:
            self.mode = mode


BLOCKS = ("\u2588", "\u00b7")      # a tape meter: solid cells, then dots
ASCII = ("#", ".")


def bar(done, target, width, marks=ASCII):
    """A fixed-width progress bar, full once the target is met."""
    if width < 1:
        return ""
    if target <= 0:
        return marks[1] * width
    filled = min(width, (done * width) // target)
    return marks[0] * filled + marks[1] * (width - filled)


def meter(done, target, width, blocks):
    """The bar as the screen shows it: a tape meter in block characters, or
    the plain ``[###...]`` where the console font has no blocks."""
    if blocks:
        return bar(done, target, width, BLOCKS)
    return "[" + bar(done, target, width) + "]"


def counter(count):
    """A word count as a tape counter: at least four digits."""
    return "%04d" % max(0, count)


def parse_goal(text):
    """Parse ``"500"``, ``"500 d"``, ``"750 session"``. ``0`` turns it off.

    Returns ``(target, mode_or_None)``; raises ``ValueError`` otherwise.
    """
    parts = text.strip().lower().split()
    if not parts or len(parts) > 2 or not parts[0].isdigit():
        raise ValueError("not a goal")
    target = int(parts[0])
    if target > 1000000:
        raise ValueError("too large")
    mode = None
    if len(parts) == 2:
        if parts[1] and MODE_DAILY.startswith(parts[1]):
            mode = MODE_DAILY
        elif parts[1] and MODE_SESSION.startswith(parts[1]):
            mode = MODE_SESSION
        else:
            raise ValueError("mode is d or s")
    return target, mode
