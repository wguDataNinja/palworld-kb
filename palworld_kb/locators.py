from palworld_kb.paths import ENTITY_PATTERN, DOC_PATTERN, VIDEO_ID_PATTERN
from palworld_kb.errors import InvalidInput


def validate_locator(locator):
    kind = locator.get("kind")
    if not kind:
        raise InvalidInput("Locator must have a 'kind' field")
    if kind == "heading":
        if not locator.get("heading"):
            raise InvalidInput("Heading locator requires 'heading' field")
    elif kind == "timestamp":
        vid = locator.get("video_id")
        if not vid or not VIDEO_ID_PATTERN.match(vid):
            raise InvalidInput(f"Invalid video_id in timestamp locator: {vid}")
        ss = locator.get("start_seconds", 0)
        es = locator.get("end_seconds", 0)
        if not isinstance(ss, (int, float)) or ss < 0:
            raise InvalidInput("start_seconds must be non-negative")
        if not isinstance(es, (int, float)) or es < ss:
            raise InvalidInput("end_seconds must be >= start_seconds")
    elif kind == "record_section":
        rid = locator.get("record_id")
        if not rid:
            raise InvalidInput("record_section locator requires 'record_id'")
        if not locator.get("heading"):
            raise InvalidInput("record_section locator requires 'heading'")
    else:
        raise InvalidInput(f"Unknown locator kind: {kind}")
    return True
