import pytest

pytest.importorskip("torch")

from research.public_data import fiot_cnn as v1
from research.public_data import fiot_cnn2 as v2
from research.public_data.fraunhofer import SampleRef


def rows(prefix, labels, per_class):
    return [SampleRef(f"data_FIOT/{prefix}{label}{i:03d}_0.npy", label, f"{prefix}{label}{i:03d}", 0, -1, -1.0)
            for label in labels for i in range(per_class)]


def test_chirp_partition_matches_the_fiot_cnn_1_rule():
    train, test = rows("1", range(9), 10), rows("2", range(9), 3)
    old, labels, _ = v1.partition_rows(train, test)
    new, new_labels = v2.partition(train, v1.HOLDOUT)
    assert labels == new_labels
    for role in ("fit", "selection", "calibration"):
        assert [r.recording_id for r in old[role]] == [r.recording_id for r in new[role]]


def test_other_holdouts_exclude_only_that_class_and_stay_disjoint():
    train = rows("1", range(9), 10)
    roles, labels = v2.partition(train, 6)
    assert 6 not in labels and 2 in labels
    ids = [set(r.recording_id for r in roles[k]) for k in roles]
    assert not (ids[0] & ids[1] or ids[0] & ids[2] or ids[1] & ids[2])
    assert all(r.label != 6 for k in roles for r in roles[k])
