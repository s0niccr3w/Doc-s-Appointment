from enum import IntEnum


class AppointmentStatus(IntEnum):
    """Stored and sent over the API as an integer (Pending = 0 ... Cancelled = 4)."""

    PENDING = 0
    APPROVED = 1
    SCHEDULED = 2
    COMPLETED = 3
    CANCELLED = 4
