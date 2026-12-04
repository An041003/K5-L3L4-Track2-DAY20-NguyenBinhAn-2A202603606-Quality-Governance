from datetime import datetime

from duckdb import DuckDBPyConnection

from lib.clock import parse_utc
from lib.db import compare_groups, compare_orders
from lib.silver_rules import group_by_key
from lib.types import DedupResult, Event, GateResult


def validate_envelope(raw: object) -> str | None:
    if not isinstance(raw, dict) or raw.get('op') not in ('c', 'u'):
        return 'BAD_OP'
    after, source = raw.get('after'), raw.get('source')
    if not isinstance(after, dict):
        return 'MISSING_AFTER'
    if not isinstance(source, dict):
        return 'MISSING_SOURCE'
    order = after.get('order_id')
    if not isinstance(order, str) or not order.strip():
        return 'EMPTY_ORDER_ID'
    seq = source.get('source_seq')
    if type(seq) is not int or not 0 <= seq < 2**63:
        return 'BAD_SOURCE_SEQ'
    try:
        parse_utc(after.get('event_at'))
        parse_utc(raw.get('ingest_ts'))
    except ValueError:
        return 'BAD_TIMESTAMP'
    receipt = raw.get('ingest_id')
    if not isinstance(receipt, str) or not receipt.strip():
        return 'BAD_INGEST_ID'
    return None


def deduplicate(events: list[Event]) -> DedupResult:
    kept, replay, quarantine = [], [], []
    for _, group in sorted(group_by_key(events).items()):
        ordered = sorted(group, key=lambda e: (e.ingest_ts, e.ingest_id))
        if len({e.payload for e in ordered}) > 1:
            quarantine.extend(e.ingest_id for e in ordered)
        else:
            kept.append(ordered[0])
            replay.extend(e.ingest_id for e in ordered[1:])
    return DedupResult(kept, sorted(replay), sorted(quarantine))


def reconcile(con: DuckDBPyConnection, candidate_id: str, cutoff: datetime) -> GateResult:
    upstream, count, diffs = compare_groups(con, candidate_id, cutoff)
    if upstream:
        return GateResult('HOLD', 'UPSTREAM_HOLD')
    if not count:
        return GateResult('HOLD', 'EMPTY_SILVER', diffs)
    if diffs:
        return GateResult('HOLD', 'GROUP_MISMATCH', diffs, compare_orders(con, candidate_id, cutoff))
    return GateResult('PUBLISH', 'RECONCILED')
