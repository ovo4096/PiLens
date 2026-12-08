"""Read wall-clock clip ranges without decoding video or concatenating files."""
from datetime import date, datetime, timedelta
from functools import lru_cache
import math
import struct


def boxes(stream, start, end):
    for _ in range(1024):
        if end - start < 8:
            return
        stream.seek(start)
        length, name = struct.unpack(">I4s", stream.read(8))
        header = 8
        if length == 1:
            length, = struct.unpack(">Q", stream.read(8))
            header = 16
        elif length == 0:
            length = end - start
        if not header <= length <= end - start:
            return
        yield name, start + header, start + length
        start += length


@lru_cache(maxsize=1024)
def duration(path, mtime, size):
    try:
        with path.open("rb") as stream:
            for name, start, end in boxes(stream, 0, size):
                if name != b"moov":
                    continue
                for field, position, limit in boxes(stream, start, end):
                    if field != b"mvhd" or limit-position < 20:
                        continue
                    stream.seek(position)
                    data = stream.read(min(32, limit-position))
                    if data[0] == 0:
                        scale, ticks = struct.unpack_from(">II", data, 12)
                        unknown = 0xffffffff
                    elif data[0] == 1:
                        scale, ticks = struct.unpack_from(">IQ", data, 20)
                        unknown = 0xffffffffffffffff
                    else:
                        return None
                    if scale and ticks not in (0, unknown):
                        return min(86400.0, ticks / scale)
    except (OSError, struct.error, IndexError):
        return None


def ranges(recorder, day):
    midnight = datetime.combine(day, datetime.min.time())
    entries, _ = recorder.files()
    clips = []
    for name, label, size in entries:
        if not (day-timedelta(days=1)).isoformat() <= label[:10] <= day.isoformat():
            continue
        path = recorder.file(name)
        if path is None:
            continue
        try:
            stat = path.stat()
            elapsed = (datetime.fromisoformat(label) - midnight).total_seconds()
        except (OSError, ValueError):
            continue
        length = duration(path, stat.st_mtime_ns, stat.st_size)
        if length is None or elapsed + length <= 0 or elapsed >= 86400:
            continue
        clips.append({"name":name, "date":label, "size":size, "start":elapsed,
                      "end":min(86400, math.ceil(elapsed + length)),
                      "kind":"motion" if name.endswith("-motion.mp4") else "manual"})
    return sorted(clips,key=lambda clip: (clip["start"],clip["name"]))


def parse_day(value):
    if value is None:
        return date.today()
    parsed = date.fromisoformat(value)
    if value != parsed.isoformat() or not 1970 <= parsed.year < 9999:
        raise ValueError("Invalid timeline date")
    return parsed
