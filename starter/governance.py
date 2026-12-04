import re

from lib.types import (
    AccessRequest, Classification, Decision, GatewayConnection, PiiSpan, PiiType, Principal,
)
from lib.vn_codes import PROVINCE_CODES

_EMAIL = r"[A-Za-z0-9!#$%&'*+/=?^_\x60{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_\x60{|}~-]+)*@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)*\.[A-Za-z]{2,63}"
_PHONE = r'(?:0|\+84)[ .-]?[35789](?:[ .-]?[0-9]){8}'
_NATIONAL_ID = r'(?:' + '|'.join(sorted(PROVINCE_CODES)) + r')[0-9]{9}'
_PATTERNS = (
    ('EMAIL', _EMAIL), ('PHONE', _PHONE), ('NATIONAL_ID', _NATIONAL_ID),
)
_SPANS = re.compile(
    r'(?P<EMAIL>(?<![\w.@])' + _EMAIL + r'(?![\w@-]))|'
    r'(?P<PHONE>(?<![\w.+-])' + _PHONE + r'(?!\w|[ .-][0-9]))|'
    r'(?P<NATIONAL_ID>(?<![\w.-])' + _NATIONAL_ID + r'(?!\w|[ .-][0-9]))'
)
_QUERY = ('SELECT order_id, region, order_status, amount_vnd, masked_email, delivery_note '
          'FROM serving.orders_agent WHERE region = ? ORDER BY order_id')


def detect_pii(value: str | None) -> PiiType | None:
    if not isinstance(value, str) or not value.strip():
        return None
    for label, pattern in _PATTERNS:
        if re.fullmatch(pattern, value.strip()):
            return label
    return None


def find_pii_spans(text: str) -> list[PiiSpan]:
    return [PiiSpan(match.start(), match.end(), match.lastgroup) for match in _SPANS.finditer(text or '')]


def classify_columns(samples: dict[str, list[str | None]], threshold: float = 0.8) -> dict[str, Classification]:
    if not 0 <= threshold <= 1:
        raise ValueError('threshold outside [0, 1]')
    labels = {}
    for field, values in samples.items():
        useful = [v for v in values if isinstance(v, str) and v.strip()]
        labels[field] = 'restricted' if not useful or sum(detect_pii(v) is not None for v in useful) / len(useful) >= threshold else 'internal'
    return labels


def decide(principal: Principal | None, request: AccessRequest) -> Decision:
    if principal is None or principal.principal_id != request.principal_id:
        return Decision(False, 'UNKNOWN_PRINCIPAL')
    if principal.role != 'agent':
        return Decision(False, 'ROLE_DENIED')
    if request.action != 'read':
        return Decision(False, 'ACTION_DENIED')
    if request.resource != 'orders_agent':
        return Decision(False, 'RESOURCE_DENIED')
    if principal.region not in ('NORTH', 'CENTRAL', 'SOUTH') or request.region != principal.region:
        return Decision(False, 'REGION_DENIED')
    return Decision(True, 'ALLOW_REGION', principal.region)


def read_orders(con: GatewayConnection, decision: Decision) -> list[dict]:
    if not decision.allow or not decision.region:
        return []
    cursor = con.execute(_QUERY, [decision.region])
    keys = [column[0] for column in cursor.description]
    return [dict(zip(keys, row)) for row in cursor.fetchall()]
