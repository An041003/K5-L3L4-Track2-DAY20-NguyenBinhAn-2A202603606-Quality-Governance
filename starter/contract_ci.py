from typing import Literal

from lib.contracts import (
    contract_columns, contract_primary_key, enum, fixture_valid, logical_type,
    migration_matches, valid_contract, version,
)
from lib.types import Approval, Change, CiResult, Contract, Migration, Ownership


def classify_changes(base: Contract, proposed: Contract) -> list[Change]:
    old, new = contract_columns(base), contract_columns(proposed)
    changes = []
    for field in sorted(old.keys() - new.keys()):
        changes.append(Change(field, 'REMOVE', 'BREAKING', old[field]))
    for field in sorted(new.keys() - old.keys()):
        changes.append(Change(field, 'ADD', 'BREAKING' if new[field].get('required') else 'COMPATIBLE', after=new[field]))
    for field in sorted(old.keys() & new.keys()):
        a, b = old[field], new[field]
        ta, tb = logical_type(a), logical_type(b)
        if ta != tb:
            changes.append(Change(field, 'TYPE', 'COMPATIBLE' if (ta, tb) == ('int', 'bigint') else 'BREAKING', ta, tb))
        ra, rb = bool(a.get('required')), bool(b.get('required'))
        if ra != rb:
            changes.append(Change(field, 'REQUIRED', 'BREAKING' if rb else 'COMPATIBLE', ra, rb))
        ea, eb = enum(a), enum(b)
        sa, sb = None if ea is None else set(ea), None if eb is None else set(eb)
        if sa != sb:
            compatible = sb is None or (sa is not None and sa <= sb)
            changes.append(Change(field, 'ENUM', 'COMPATIBLE' if compatible else 'BREAKING', ea, eb))
        for prop in ('description', 'classification'):
            if a.get(prop) != b.get(prop):
                changes.append(Change(field, prop.upper(), 'COMPATIBLE', a.get(prop), b.get(prop)))
    pa, pb = contract_primary_key(base), contract_primary_key(proposed)
    if pa != pb:
        changes.append(Change('primary_key', 'PRIMARY_KEY', 'BREAKING', pa, pb))
    return changes


def required_bump(changes: list[Change]) -> Literal['major', 'minor', 'patch']:
    if any(c.classification == 'BREAKING' for c in changes):
        return 'major'
    if any(c.kind != 'DESCRIPTION' for c in changes):
        return 'minor'
    return 'patch'


def contract_gate(base: Contract, proposed: Contract, migration: Migration | None,
                  trusted_approvals: list[Approval], ownership: Ownership,
                  rows: list[dict[str, object]]) -> CiResult:
    if not valid_contract(base) or not valid_contract(proposed) or base.document['id'] != proposed.document['id']:
        return CiResult('BLOCK', 'INVALID_CONTRACT')
    changes = classify_changes(base, proposed)
    old, new = version(base), version(proposed)
    bump = required_bump(changes)
    major = new[0] > old[0]

    def block(reason, fixture='SKIPPED'):
        return CiResult('BLOCK', reason, fixture, changes)

    if bump == 'major' and not major:
        return block('BREAKING_REQUIRES_MAJOR')
    if new <= old or (bump == 'minor' and new[:2] <= old[:2]):
        return block('VERSION_BUMP_TOO_SMALL')
    if major:
        approved = {a.consumer_id for a in trusted_approvals
                    if a.to_version == proposed.document['version'] and a.candidate_sha256 == proposed.sha256}
        if not ownership.required_consumers <= approved:
            return block('MISSING_CONSUMER_APPROVAL')
        if not migration_matches(base, proposed, migration):
            return block('MIGRATION_MISMATCH')
    if not fixture_valid(proposed, rows, migration if major else None):
        return block('FIXTURE_FAILED', 'FAIL')
    return CiResult('PASS', 'MIGRATION_VERIFIED' if major else 'COMPATIBLE_CHANGE', 'PASS', changes)
