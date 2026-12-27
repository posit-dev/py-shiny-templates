import json
import re
from pathlib import Path
from typing import NamedTuple


class Report(NamedTuple):
    revision: str
    minutes: int
    duplicates: int
    cents: int

    def summary(self):
        dollars, cents = divmod(self.cents, 100)
        noun = "duplicate" if self.duplicates == 1 else "duplicates"
        return (
            f"{self.minutes} min, ${dollars:,}.{cents:02d} total "
            f"({self.duplicates} {noun} removed)"
        )

    def csv(self):
        # Prefix the ID so spreadsheets keep leading zeros.
        return (
            "batch,minutes,duplicates,total_cents\r\n"
            f"batch-{self.revision},{self.minutes},{self.duplicates},{self.cents}\r\n"
        )


def load_report(path: Path) -> Report:
    """Read a completed timesheet from a local worker's status output."""
    receipt = json.loads(path.read_text(encoding="utf-8"))
    if receipt["state"] != "succeeded":
        raise ValueError("Wait for the worker to finish before exporting.")
    revision = receipt["revision"]
    if not re.fullmatch("[0-9a-f]{32}", revision):
        raise ValueError("Expected a 32-digit hexadecimal revision.")
    result = receipt["result"]
    totals = result["minutes"], result["duplicates"], result["totalCents"]
    if not all(type(n) is int and 0 <= n < 2**53 for n in totals):
        raise ValueError("Expected nonnegative integer timesheet totals.")
    return Report(revision, *totals)
