"""Read a scoped change plan and actual results from stdin. No filesystem or API calls."""
import json
import sys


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
        if not isinstance(text, str) or not text.strip() or mode not in ('line', 'first_line', 'contains', 'absent'):
            raise ValueError('pattern')
        if not isinstance(names, list) or not names or not all(isinstance(k,str) and k.strip() for k in names):
            raise ValueError('targets')
        if len(names) != len(set(names)):
            raise ValueError('duplicate target')
        for i, name in enumerate(names, 1):
            actual = observed.get(name)
            if not isinstance(actual, str) or not actual.strip():
                reason = 'missing'
            else:
                ok = {'line': text in actual.splitlines(),
                      'first_line': actual.splitlines()[0] == text,
                      'contains': text in actual,
                      'absent': text not in actual}[mode]
                if ok:
                    continue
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
