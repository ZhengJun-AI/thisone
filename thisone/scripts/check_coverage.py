"""Read a scoped change plan and actual results from stdin. No filesystem or API calls."""
import json
import sys


MODES = ("exact", "line", "first_line", "contains", "absent")


def matches(actual, text, mode):
    if mode == "exact":
        return actual == text
    if mode == "line":
        return text in actual.splitlines()
    if mode == "first_line":
        return actual.splitlines()[0] == text
    if mode == "contains":
        return text in actual
    if mode == "absent":
        return text not in actual
    raise ValueError("pattern")


def unique_fields(pairs):
    if len(pairs) != len(dict(pairs)):
        raise ValueError('duplicate field')
    return dict(pairs)


def verify(data):
    if not isinstance(data, dict) or set(data) != {'expected', 'observed'}:
        raise ValueError('record')
    expected, observed = data['expected'], data['observed']
    if not isinstance(expected, list) or not expected or not isinstance(observed, dict):
        raise ValueError('payload')
    errors = []
    for n, rule in enumerate(expected, 1):
        if not isinstance(rule, dict) or set(rule) != {'text', 'targets', 'match'}:
            raise ValueError('rule')
        text, names, mode = rule['text'], rule['targets'], rule['match']
        if mode not in MODES or not isinstance(text, str) or (mode != "exact" and not text.strip()):
            raise ValueError('pattern')
        if not isinstance(names, list) or not names or not all(isinstance(k,str) and k.strip() for k in names):
            raise ValueError('targets')
        if len(names) != len(set(names)):
            raise ValueError('duplicate target')
        for i, name in enumerate(names, 1):
            actual = observed.get(name)
            if not isinstance(actual, str) or (mode != "exact" and not actual.strip()):
                reason = 'missing'
            elif matches(actual, text, mode):
                continue
            else:
                reason = 'mismatch'
            # Only report positions. Do not echo filenames, approvals or payloads.
            errors.append({'rule': n, 'target': i, 'reason': reason})
    return errors


def main():
    try:
        raw = sys.stdin.buffer.read(1048577)
        if len(raw) > 1048576:
            raise ValueError('oversize')
        missing = verify(json.loads(raw.decode('utf-8'), object_pairs_hook=unique_fields))
    except (ValueError, RecursionError, OSError):
        print('{"match":false,"check":"input"}')
        return 2
    print(json.dumps({'match': not missing, 'check': missing}))
    return int(bool(missing))


if __name__ == '__main__':
    sys.exit(main())
