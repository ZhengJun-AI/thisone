"""Compare two local text action records. Never sends, approves or stores content."""
import json
import sys

FIELDS = ('operation', 'target', 'body')


def compare(record):
    if not isinstance(record, dict) or set(record) != {'approved', 'prepared', 'prior'}:
        return ['record']
    left, right = record['approved'], record['prepared']
    if any(not isinstance(r, dict) or set(r) != set(FIELDS) for r in (left, right)):
        return ['fields']
    errors = [] if record['prior'] == 'not_attempted' else ['prior']
    for key in FIELDS:
        value = left[key]
        if (not isinstance(value, str) or not value.strip() or value != right[key]
                or (key == 'operation' and value not in ('send', 'publish'))):
            errors.append(key)
    return errors


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate field')
    return dict(pairs)


def main():
    try:
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError('oversize')
        record = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_fields)
        reasons = compare(record)
    except (ValueError, RecursionError, OSError):
        reasons = ['input']
    print(json.dumps({'match': not reasons, 'check': reasons}))
    return int(bool(reasons))


if __name__ == '__main__':
    sys.exit(main())
