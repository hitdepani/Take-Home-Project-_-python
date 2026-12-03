"""Capsule model with unlock-date verification and dictionary serialization."""

from datetime import date, datetime

DATE_FORMAT = "%d-%m-%Y"


class Capsule:
    """Represents a single time capsule locked until a specified date."""

    def __init__(self, title: str, message: str, unlock_date: date) -> None:
        self.title = title
        self.message = message
        self.unlock_date = unlock_date

    def is_ready(self) -> bool:
        """Return True on or after the unlock date."""
        return date.today() >= self.unlock_date

    def status(self) -> str:
        """Return 'Ready' if unlocked, otherwise 'Locked'."""
        return "Ready" if self.is_ready() else "Locked"

    def days_remaining(self) -> int:
        """Return the number of days left until the capsule unlocks."""
        delta = (self.unlock_date - date.today()).days
        return max(0, delta)

    def formatted_date(self) -> str:
        """Return the unlock date formatted as DD-MM-YYYY."""
        return self.unlock_date.strftime(DATE_FORMAT)

    def to_dict(self) -> dict[str, str]:
        """Convert the capsule to a dictionary for JSON file storage."""
        return {
            "title": self.title,
            "message": self.message,
            "unlock_date": self.formatted_date(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Capsule":
        """Recreate a Capsule object from a saved dictionary."""
        unlock_date = datetime.strptime(data["unlock_date"], DATE_FORMAT).date()
        return cls(
            title=data["title"],
            message=data["message"],
            unlock_date=unlock_date,
        )