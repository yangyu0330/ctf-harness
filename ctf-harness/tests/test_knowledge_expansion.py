"""Synthetic checks for curated guidance and the added mathematical libraries.

These use authored inputs only. They do not execute challenge programs, contact
targets, or establish that an agent will solve unseen competition problems.
"""
import io
import json
import random
import struct
import unicodedata
import zlib

import networkx as nx
import numpy as np
import pytest
import sympy as sp
from hypothesis import assume, find, given, settings, strategies as st
from hypothesis.errors import FailedHealthCheck, Unsatisfiable
from PIL import Image
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import GroupKFold, KFold, TimeSeriesSplit, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def test_disk_coordinates_use_sector_size_before_block_conversion():
    start_sector, sector_bytes, block_bytes = 2048, 4096, 1024
    disk_offset = start_sector * sector_bytes + 5 * block_bytes + 7
    block, within = divmod(disk_offset - start_sector * sector_bytes, block_bytes)
    assert (block, within) == (5, 7)
    assert start_sector * sector_bytes + block * block_bytes + within == disk_offset
    assert disk_offset // block_bytes - start_sector != block


def test_png_ihdr_crc_rejects_a_changed_height():
    stream = io.BytesIO()
    Image.new("RGB", (4, 3), color=(20, 30, 40)).save(stream, format="PNG")
    original = stream.getvalue()
    assert original[:8] == b"\x89PNG\r\n\x1a\n" and original[12:16] == b"IHDR"
    stored_crc = struct.unpack(">I", original[29:33])[0]
    corrupted = original[:20] + struct.pack(">I", 7) + original[24:]
    assert zlib.crc32(corrupted[12:29]) != stored_crc
    # Only a tiny authored range: this is not an unbounded repair routine.
    candidates = [h for h in range(1, 9)
                  if zlib.crc32(corrupted[12:20] + struct.pack(">I", h) + corrupted[24:29]) == stored_crc]
    assert candidates == [3]


def test_png_file_size_does_not_determine_height():
    solid, noisy = io.BytesIO(), io.BytesIO()
    Image.new("RGB", (32, 32)).save(solid, format="PNG")
    data = random.Random(42).randbytes(32 * 32 * 3)
    Image.frombytes("RGB", (32, 32), data).save(noisy, format="PNG")
    assert len(solid.getvalue()) != len(noisy.getvalue())
    assert Image.open(io.BytesIO(solid.getvalue())).size == Image.open(io.BytesIO(noisy.getvalue())).size == (32, 32)


def test_sympy_underdetermined_system_retains_free_parameters():
    matrix, rhs = sp.Matrix([[1, 2, 3]]), sp.Matrix([6])
    x, y, z = sp.symbols("x y z")
    solution = next(iter(sp.linsolve((matrix, rhs), (x, y, z))))
    assert matrix * sp.Matrix(solution) == rhs
    assert solution[0].free_symbols == {y, z}
    assert matrix.rank() == 1 and len(matrix.nullspace()) == 2


def test_sympy_numeric_invertibility_and_original_residual():
    matrix = sp.Matrix([[1, 2], [3, 4]])
    assert matrix.det().is_zero is False
    assert matrix * matrix.inv() == sp.eye(2)
    singular = sp.Matrix([[1, 2], [2, 4]])
    assert singular.det().is_zero is True


def test_graph_hops_weights_and_direction_are_distinct():
    graph = nx.DiGraph()
    graph.add_weighted_edges_from([(0, 2, 5), (0, 1, 1), (1, 2, 1)])
    assert nx.shortest_path(graph, 0, 2) == [0, 2]
    assert nx.shortest_path(graph, 0, 2, weight="weight") == [0, 1, 2]
    with pytest.raises(nx.NetworkXNoPath):
        nx.shortest_path(graph, 2, 0)


def test_maximum_weight_is_not_maximum_cardinality():
    graph = nx.Graph()
    graph.add_weighted_edges_from([(0, 1, 1), (1, 2, 10), (2, 3, 1)])
    weight_optimal = nx.max_weight_matching(graph)
    cardinality_optimal = nx.max_weight_matching(graph, maxcardinality=True)
    assert len(weight_optimal) == 1 and len(cardinality_optimal) == 2
    assert nx.is_matching(graph, cardinality_optimal)


def test_graph_json_retains_node_types_and_explicit_edge_key():
    graph = nx.DiGraph()
    graph.add_edge(1, "1", weight=7)
    encoded = json.dumps(nx.node_link_data(graph, edges="links"))
    restored = nx.node_link_graph(json.loads(encoded), edges="links")
    assert restored.is_directed() and set(restored) == {1, "1"}
    assert restored[1]["1"]["weight"] == 7 and not restored.has_edge("1", 1)


def test_group_split_has_no_shared_group():
    data, labels, groups = np.arange(12).reshape(-1, 1), np.tile([0, 1], 6), np.repeat(np.arange(6), 2)
    folds = list(GroupKFold(n_splits=3).split(data, labels, groups))
    assert len(folds) == 3
    for train, validation in folds:
        assert not set(groups[train]) & set(groups[validation])


def test_time_split_uses_past_for_training():
    data = np.arange(18).reshape(-1, 1)
    for train, validation in TimeSeriesSplit(n_splits=3).split(data):
        assert max(train) < min(validation)


def test_pipeline_refits_preprocessing_inside_each_fold():
    data = np.array([[0.0], [2.0], [100.0], [102.0]])
    labels = np.array([0, 1, 0, 1])
    pipeline = make_pipeline(StandardScaler(), DummyClassifier(strategy="most_frequent"))
    result = cross_validate(pipeline, data, labels, cv=KFold(n_splits=2), return_estimator=True)
    fitted_means = [float(estimator.named_steps["standardscaler"].mean_[0]) for estimator in result["estimator"]]
    assert fitted_means == [101.0, 1.0]
    assert all(mean != float(data.mean()) for mean in fitted_means)


@settings(max_examples=80, deadline=None, database=None, derandomize=True)
@given(st.text(alphabet=st.characters(codec="utf-8"), max_size=40))
def test_authored_unicode_domain_roundtrip_and_normalization(text):
    assert text.encode("utf-8").decode("utf-8") == text
    normalized = unicodedata.normalize("NFC", text)
    assert unicodedata.normalize("NFC", normalized) == normalized


def test_counterexample_refutes_character_count_equals_byte_count():
    counterexample = find(st.sampled_from(["A", "é", "한"]),
                          lambda value: len(value.encode("utf-8")) != len(value),
                          settings=settings(max_examples=20, database=None, derandomize=True))
    assert counterexample in {"é", "한"}


def test_all_discarded_inputs_are_not_a_passing_property():
    @settings(max_examples=10, deadline=None, database=None, derandomize=True)
    @given(st.integers(min_value=0, max_value=10))
    def impossible_property(value):
        assume(value < 0)
        raise AssertionError("Unreachable")
    with pytest.raises((FailedHealthCheck, Unsatisfiable)):
        impossible_property()
