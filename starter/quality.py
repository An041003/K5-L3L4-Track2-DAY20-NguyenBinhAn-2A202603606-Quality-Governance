from lib.types import BatchAction, RuleResult, RuleSpec


def summarize_rule(rule: RuleSpec, eligible_count: int, bad_ids: list[str]) -> RuleResult:
    ids = sorted(set(bad_ids))
    if eligible_count < 0 or len(ids) > eligible_count:
        raise ValueError('Invalid denominator or violation count')
    if eligible_count == 0:
        rate, outcome = None, 'NO_DATA'
        action = 'WARN' if rule.severity == 'WARN' else 'HOLD'
    else:
        good = eligible_count - len(ids)
        rate = good / eligible_count
        outcome = 'PASS' if good * 100 >= rule.threshold * eligible_count else 'FAIL'
        action = 'PASS' if outcome == 'PASS' else rule.action
    return RuleResult(rule.rule_id, eligible_count, ids, rate, outcome, rule.severity, action)


def decide_action(results: list[RuleResult]) -> BatchAction:
    severity = {'PASS': 0, 'WARN': 1, 'QUARANTINE': 2, 'HOLD': 3}
    return max((r.action for r in results), key=severity.__getitem__, default='PASS')
