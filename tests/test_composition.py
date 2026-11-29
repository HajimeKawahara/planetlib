"""Compose real catalog definitions without duplicating their equations."""

import json
import subprocess
import sys

import pytest
import yaml

from mceg import load_contract, mathematical_model_digest
from mceg.validator import read_document
from tools.planetlib import ROOT, main


EXAMPLE = ROOT / "examples/two_reservoirs"
MODEL = "example.two_reservoirs.model"


def arguments(tmp_path):
    return ["build", str(EXAMPLE / "template.yaml"),
            "--lock", str(EXAMPLE / "imports.lock.json"),
            "--composition", str(EXAMPLE / "composition/model.yaml"),
            "--output", str(tmp_path / "model.yaml"),
            "--build-map", str(tmp_path / "build.json")]


def test_two_instances_are_native_and_keep_only_explicit_sharing(tmp_path):
    result = subprocess.run(
        [sys.executable, "-I", str(ROOT / "tools/planetlib.py"), *arguments(tmp_path)],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    contract = load_contract(tmp_path / "model.yaml")
    composed = next(m for m in contract.mathematical_models if m.id == MODEL)
    source_pin = read_document(EXAMPLE / "imports.lock.json")["imports"][0]["model"]
    assert mathematical_model_digest(contract, source_pin["id"], source_pin["revision"]) == source_pin["sha256"]

    # Two reservoirs use four existing definitions eight times, with no formula copies.
    assert len(contract.equations) == 4
    assert len(composed.relations) == 8
    assert len(composed.quantities) == 12
    by_reservoir = {}
    for reservoir in ("left", "right"):
        relations = [r for r in composed.relations
                     if r.quantities.get("n1") == f"{reservoir}_n1"]
        assert len(relations) == 4
        used = {q for relation in relations for q in relation.quantities.values()}
        assert {f"{reservoir}_n1", f"{reservoir}_n2", f"{reservoir}_G",
                f"{reservoir}_u1", f"{reservoir}_u2"} <= used
        by_reservoir[reservoir] = used
    assert by_reservoir["left"] & by_reservoir["right"] == {"u01", "u02"}
    assert not contract.assessments
    assert not contract.bindings
    assert [c.id for c in contract.claims] == ["example.two_reservoirs.distinct_instances"]

    build_map = json.loads((tmp_path / "build.json").read_text())
    assert build_map["format"] == "mceg_model_build_v1"
    assert set(build_map["composition"]["components"]) == {"left", "right"}
    native = subprocess.run(
        [sys.executable, "-I", "-m", "mceg", "model", str(tmp_path / "model.yaml"),
         "--model", MODEL, "--format", "json"],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert native.returncode == 0, native.stdout + native.stderr
    assert json.loads(native.stdout)["format"] == "mceg_mathematical_graph_v1"


def test_incomplete_composition_fails_before_writing_artifacts(tmp_path, capsys):
    composition = read_document(EXAMPLE / "composition/model.yaml")
    del composition["components"]["right"]["quantities"]["n1"]
    path = tmp_path / "incomplete.yaml"
    path.write_text(yaml.safe_dump(composition))
    args = arguments(tmp_path)
    args[args.index("--composition") + 1] = str(path)
    assert main(args) == 1
    assert capsys.readouterr().err
    assert not (tmp_path / "model.yaml").exists()
    assert not (tmp_path / "build.json").exists()


def test_composition_preserves_adopter_reading_and_quantity_links(tmp_path):
    document = read_document(EXAMPLE / "template.yaml")
    quantity = {"id": document["quantities"][0]["id"], "revision": "1"}
    document["claims"][0]["quantities"] = [quantity]
    evidence = document["evidence"][0]
    evidence.update(content="## Reservoir meaning\n\nThe left amount is independently prescribed.",
                    provenance={"role": "primary", "location": "Reservoir meaning",
                                "inspection": "inspected", "note": "Authored example explanation."})
    template = tmp_path / "reading.yaml"
    template.write_text(yaml.safe_dump(document))
    args = arguments(tmp_path)
    args[1] = str(template)
    assert main(args) == 0
    contract = load_contract(tmp_path / "model.yaml")
    assert contract.claims[0].quantities[0].model_dump() == quantity
    actual = next(item for item in contract.evidence if item.id == evidence["id"])
    assert actual.content == evidence["content"]
    assert actual.provenance.location == "Reservoir meaning"
    assert not contract.assessments


@pytest.mark.parametrize("missing", ["--composition", "--build-map"])
def test_composition_and_build_map_are_requested_together(tmp_path, missing):
    args = arguments(tmp_path)
    index = args.index(missing)
    del args[index:index + 2]
    with pytest.raises(SystemExit) as error:
        main(args)
    assert error.value.code == 2


@pytest.mark.parametrize("destination", ["model.yaml", "composition.yaml"])
def test_build_map_cannot_overwrite_contract_or_composition(tmp_path, destination):
    args = arguments(tmp_path)
    composition = tmp_path / "composition.yaml"
    original = (EXAMPLE / "composition/model.yaml").read_bytes()
    composition.write_bytes(original)
    args[args.index("--composition") + 1] = str(composition)
    args[args.index("--build-map") + 1] = str(tmp_path / destination)
    assert main(args) == 1
    assert composition.read_bytes() == original
    assert not (tmp_path / "model.yaml").exists()
