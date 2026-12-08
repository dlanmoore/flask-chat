"""Fixed chat rooms shared by routes, templates and socket handlers."""

ROOM_IDS = tuple(range(1, 9))
ROOM_NAMES = {room: f"Room {room}" for room in ROOM_IDS}


def room_name(room):
    """Return the display name for a room number."""
    return ROOM_NAMES.get(room)


def room_channel(room):
    """Return the Socket.IO channel name for a room number."""
    return f"room-{room}"


def parse_room(value):
    """Return a valid room number, or None when the value is invalid."""
    try:
        room = int(value)
    except (TypeError, ValueError):
        return None

    return room if room in ROOM_IDS else None
