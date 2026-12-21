"""IDA overlay for the supplied linear ESB layout. Preview by default."""
import hashlib
import json
from pathlib import Path
import ida_bytes as ib
import ida_name as names
import ida_segment as seg
import ida_idaapi

APPLY = False
RENAME_AUTOMATIC = True
HERE = Path(__file__).resolve().parent
MAP = json.loads((HERE / "map.json").read_text(encoding="utf8"))
MARK = "[ESB-6809] "


def preflight():
    errors = []
    for start, size, label, digest in MAP["segments"]:
        s = seg.getseg(start)
        if not s or s.start_ea != start or s.end_ea != start + size:
            errors.append("%s layout at %05X" % (label, start))
            continue
        if digest:
            data = ib.get_bytes(start, size)
            if not data or hashlib.sha256(data).hexdigest() != digest:
                errors.append("%s byte mismatch" % label)
    if errors:
        raise RuntimeError("No changes made. " + ", ".join(errors))


def run(apply=False):
    preflight()
    actions = []
    used = set()
    for ea, label, note, kind in MAP["symbols"]:
        f = ib.get_full_flags(ea)
        if ib.is_tail(f):
            actions.append(("skip-tail", ea, label))
            continue
        existing = names.get_name(ea) or ""
        owner = names.get_name_ea(ida_idaapi.BADADDR, label)
        if existing != label:
            if existing and (ib.has_user_name(f) or not RENAME_AUTOMATIC):
                actions.append(("keep-name", ea, existing))
            elif owner not in (ea, ida_idaapi.BADADDR) or label in used:
                actions.append(("conflict", ea, label))
            else:
                actions.append(("name", ea, label))
                used.add(label)
        comment = ib.get_cmt(ea, False) or ""
        if not any(x.startswith(MARK) for x in comment.splitlines()):
            text = MARK + label + "  " + note.strip()
            actions.append(("note", ea, comment + ("\n" if comment else "") + text))
    from collections import Counter
    counts = Counter()
    for action, ea, value in actions:
        success = True
        if apply and action == "name":
            success = names.set_name(ea, value, names.SN_CHECK | names.SN_NOWARN)
        if apply and action == "note":
            success = ib.set_cmt(ea, value, False)
        counts[action if success else "failed"] += 1
        if not success or action in ("conflict", "skip-tail"):
            print("%05X %s %s" % (ea, action if success else "failed", value))
    print("ESB", "APPLY" if apply else "PREVIEW", dict(counts))
    if not apply:
        print("No database changes. Inspect the summary before setting APPLY = True.")
    return counts


if __name__ == "__main__":
    run(APPLY)
