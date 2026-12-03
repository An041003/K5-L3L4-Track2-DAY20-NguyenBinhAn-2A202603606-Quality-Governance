import pytest

from lib.io import read_json
from lib.paths import FIXTURES
from stretch.erasure import erasure_plan
from stretch.training_gate import check_training
from stretch.volume import volume_check

pytestmark = pytest.mark.stretch


def attempt(label, function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except NotImplementedError:
        pytest.skip(f"Stretch {label} chưa làm")


def test_s6_volume():
    assert attempt("S6", volume_check, 1000, 260) == {"volume_ratio": 0.26, "action": "WARN"}, "Thiếu cảnh báo"
    assert attempt("S6", volume_check, 250, 260)["action"] == "PASS", "So với baseline cùng khung giờ"


def test_s7_training_gate():
    cutoff = "2026-12-03T02:00:00Z"
    row = dict(order_id="O-1", split="train", feature_id="late", prediction_at=cutoff,
               available_at="2026-12-03T02:00:01Z")
    result = attempt("S7", check_training, [row, row | {"split": "test", "feature_id": "ok",
                                                        "available_at": cutoff}])
    assert result == {"decision": "HOLD", "future_features": ["late"], "overlap_orders": ["O-1"]}, (
        "Kiểm thời điểm có feature và việc chia split"
    )


def test_s8_erasure():
    graph = read_json(FIXTURES / "s8/asset_graph.json")
    plan = attempt("S8", erasure_plan, graph["assets"], graph["source"],
                   effective_date=graph["effective_date"])
    got = {row["asset_id"]: row["action"] for row in plan["actions"]}
    assert got == {"customers": "delete", "agent_cache": "delete", "legal_archive": "retain_legal_hold",
                   "export_backup": "escalate"}, "Sai quyết định theo tài sản"
    assert len(plan["audit"]) == len(plan["actions"]), "Mỗi quyết định có một dòng audit"
