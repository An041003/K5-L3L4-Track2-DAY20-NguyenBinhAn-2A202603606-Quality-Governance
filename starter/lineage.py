from collections import defaultdict, deque

from lib.clock import parse_utc
from lib.runevent import column_lineage_facet, dataset, to_wire
from lib.types import ColumnEdge, ColumnRef, DatasetRef, ImpactResult, RunContext


def reachable(origin: ColumnRef, edges: set[ColumnEdge]) -> dict[ColumnRef, list[ColumnRef]]:
    neighbors = defaultdict(list)
    for edge in sorted(edges):
        neighbors[edge.source].append(edge.target)
    visited = {origin: [origin]}
    queue = deque([origin])
    while queue:
        node = queue.popleft()
        for child in neighbors[node]:
            if child not in visited:
                visited[child] = visited[node] + [child]
                queue.append(child)
    return visited


def build_run_event(context: RunContext, event_type: str, inputs: list[DatasetRef],
                    outputs: list[DatasetRef], column_edges: list[ColumnEdge]) -> dict:
    if event_type not in {'START', 'COMPLETE', 'FAIL'}:
        raise ValueError('Loại sự kiện lineage chưa được hỗ trợ')
    sources = [dataset(ref) for ref in sorted(inputs)]
    targets = [dataset(ref, column_lineage_facet(ref, column_edges)) for ref in sorted(outputs)] if event_type == 'COMPLETE' else []
    return to_wire(context, event_type, sources, targets)


def trace_impact(events: list[dict], origin: ColumnRef, run_ids: set[str],
                 expected_edges: set[ColumnEdge]) -> ImpactResult:
    grouped = defaultdict(list)
    for event in events:
        rid = event['run']['runId']
        if rid in run_ids:
            grouped[rid].append(event)
    observed = set()
    for group in grouped.values():
        if len(group) != 2:
            continue
        start, end = sorted(group, key=lambda event: parse_utc(event['eventTime']))
        if (start['eventType'], end['eventType']) != ('START', 'COMPLETE'):
            continue
        if any(start['job'][k] != end['job'][k] for k in ('namespace', 'name')):
            continue
        for output in end['outputs']:
            fields = output.get('facets', {}).get('columnLineage', {}).get('fields', {})
            for field, info in fields.items():
                target = ColumnRef(output['namespace'], output['name'], field)
                for source in info.get('inputFields', []):
                    observed.add(ColumnEdge(ColumnRef(source['namespace'], source['name'], source['field']), target))
    confirmed = reachable(origin, observed)
    possible = reachable(origin, observed | expected_edges)
    impacts, paths = {}, {}
    for target in sorted(possible):
        if target == origin:
            continue
        key = f'{target.name}/{target.field}'
        impacts[key] = 'CONFIRMED_IMPACT' if target in confirmed else 'POSSIBLE_IMPACT'
        paths[key] = confirmed.get(target, possible[target])
    return ImpactResult(f'{len(observed & expected_edges)}/{len(expected_edges)}', sorted(observed), impacts, paths)
