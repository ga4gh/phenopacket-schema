import importlib
import importlib.util
import json
from pathlib import Path

import pytest
from google.protobuf.json_format import MessageToDict, MessageToJson, Parse
from google.protobuf.timestamp_pb2 import Timestamp

import phenopackets
from phenopackets import OntologyClass, Phenopacket, PhenotypicFeature, Individual, Sex

# Example phenopackets shared by the Java, Rust, Python and JS tests (not in the sdist). Every *.json file
# there is tested, so a new example is picked up without changing this file.
FIXTURES = Path(__file__).resolve().parents[2] / "examples" / "v2.0"
requires_fixtures = pytest.mark.skipif(not FIXTURES.is_dir(), reason=f"{FIXTURES} not found")
EXAMPLES = sorted(FIXTURES.glob("*.json")) if FIXTURES.is_dir() else []


def read_phenopacket(name: str) -> Phenopacket:
    # Parse rejects unknown fields, so this also checks every field in the file is in the schema.
    return Parse((FIXTURES / name).read_text(encoding="utf-8"), Phenopacket())


def test_phenopacket_round_trip(tmp_path: Path):
    subject = Individual(id="Zaphod", sex="MALE", date_of_birth=Timestamp(seconds=-123456798))
    features = [
        PhenotypicFeature(type=OntologyClass(id="HG2G:00001", label="Hoopy")),
        PhenotypicFeature(type=OntologyClass(id="HG2G:00002", label="Frood")),
    ]
    original = Phenopacket(id="PPKT:1", subject=subject, phenotypic_features=features)

    path = tmp_path / "test.json"
    path.write_text(MessageToJson(original), encoding="utf-8")
    phenopacket = Parse(path.read_text(encoding="utf-8"), Phenopacket())

    assert phenopacket == original
    assert phenopacket.subject.id == "Zaphod"
    assert Sex.Name(phenopacket.subject.sex) == "MALE"
    assert [(f.type.id, f.type.label) for f in phenopacket.phenotypic_features] == [
        ("HG2G:00001", "Hoopy"),
        ("HG2G:00002", "Frood"),
    ]


@requires_fixtures
def test_phenopacket_covid():
    phenopacket = read_phenopacket("covid19.json")
    assert phenopacket.subject.id == "P123542"
    assert len(phenopacket.phenotypic_features) == 11
    assert len(phenopacket.measurements) == 2
    assert phenopacket.measurements[0].assay.id == "NCIT:C113237"
    assert phenopacket.measurements[1].assay.id == "LOINC:26474-7"
    assert phenopacket.diseases[0].term.id == "MONDO:0005015"
    assert phenopacket.diseases[1].term.label == "cardiomyopathy"
    assert phenopacket.diseases[2].onset.HasField("timestamp")


@requires_fixtures
def test_phenopacket_mcahs1():
    phenopacket = read_phenopacket("mcahs1.json")
    assert phenopacket.subject.id == "proband A"
    assert phenopacket.subject.sex == phenopackets.FEMALE == 1
    interpretation = phenopacket.interpretations[0]
    assert interpretation.progress_status == phenopackets.Interpretation.SOLVED == 3
    assert interpretation.diagnosis.disease.label == "Bethlem myopathy 1"
    variant_interpretation = interpretation.diagnosis.genomic_interpretations[0].variant_interpretation
    assert variant_interpretation.acmg_pathogenicity_classification == phenopackets.PATHOGENIC == 5
    assert variant_interpretation.variation_descriptor.allelic_state.id == "GENO:0000135"


@requires_fixtures
def test_examples_found():
    assert EXAMPLES, f"No example phenopackets found in {FIXTURES}"


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.name)
def test_example_json_round_trip(path: Path):
    phenopacket = read_phenopacket(path.name)
    assert Parse(MessageToJson(phenopacket), Phenopacket()) == phenopacket


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.name)
def test_example_binary_round_trip(path: Path):
    phenopacket = read_phenopacket(path.name)
    assert Phenopacket.FromString(phenopacket.SerializeToString()) == phenopacket


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda path: path.name)
def test_example_prints_the_same_json(path: Path):
    """The examples are canonical protobuf JSON (lowerCamelCase names, enums as names, no default values, RFC 3339
    timestamps in UTC), so printing one must give back the same JSON document."""
    phenopacket = read_phenopacket(path.name)
    assert MessageToDict(phenopacket) == json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "module",
    [
        "phenopackets.schema.v1.base_pb2",
        "phenopackets.schema.v1.interpretation_pb2",
        "phenopackets.schema.v1.phenopackets_pb2",
        "phenopackets.schema.v2",
        "phenopackets.schema.v2.phenopackets_pb2",
        "phenopackets.schema.v2.core.base_pb2",
        "phenopackets.schema.v2.core.biosample_pb2",
        "phenopackets.schema.v2.core.disease_pb2",
        "phenopackets.schema.v2.core.genome_pb2",
        "phenopackets.schema.v2.core.individual_pb2",
        "phenopackets.schema.v2.core.interpretation_pb2",
        "phenopackets.schema.v2.core.measurement_pb2",
        "phenopackets.schema.v2.core.medical_action_pb2",
        "phenopackets.schema.v2.core.meta_data_pb2",
        "phenopackets.schema.v2.core.pedigree_pb2",
        "phenopackets.schema.v2.core.phenotypic_feature_pb2",
        "phenopackets.vrs.v1.vrs_pb2",
        "phenopackets.vrsatile.v1.vrsatile_pb2",
    ],
)
def test_module_paths_match_published_package(module: str):
    """The module layout of the 2.0.2.post2+ releases on PyPI."""
    importlib.import_module(module)


def test_reexports():
    import phenopackets.schema.v2 as v2
    from phenopackets.vrsatile.v1.vrsatile_pb2 import VariationDescriptor

    assert phenopackets.Phenopacket is v2.Phenopacket is Phenopacket
    assert phenopackets.VariationDescriptor is v2.VariationDescriptor is VariationDescriptor
    assert phenopackets.Allele is v2.Allele
    assert phenopackets.__version__ != "unknown"


def test_vrs_is_not_a_top_level_ga4gh_package():
    """VRS lives under phenopackets/, so it can't clash with ga4gh.* packages such as vrs-python."""
    from phenopackets.vrs.v1 import vrs_pb2

    assert vrs_pb2.DESCRIPTOR.name == "phenopackets/vrs/v1/vrs.proto"
    assert vrs_pb2.DESCRIPTOR.package == "org.ga4gh.vrs.v1"
    spec = importlib.util.find_spec("ga4gh.vrs.v1") if importlib.util.find_spec("ga4gh") else None
    assert spec is None
