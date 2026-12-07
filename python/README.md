# phenopackets

Python bindings for the [GA4GH Phenopacket Schema](https://phenopacket-schema.readthedocs.io).

The classes are generated from the schema's [protobuf definitions](https://github.com/phenopackets/phenopacket-schema/tree/master/proto)
with protoc's Python generator. Every message is a standard `google.protobuf` message, so the
`protobuf` package's JSON and binary helpers work with them, and the package ships `.pyi` type stubs.
JSON follows the canonical [protobuf JSON mapping](https://protobuf.dev/programming-guides/json/), so it's the same
JSON the Java, Rust and JS libraries read and write.

Requires Python 3.10 or newer.

```bash
pip install phenopackets   # or: uv add phenopackets
```

## Usage

```python
from google.protobuf.json_format import MessageToJson, Parse
from google.protobuf.timestamp_pb2 import Timestamp

from phenopackets import Individual, OntologyClass, Phenopacket, PhenotypicFeature

# Read a phenopacket from JSON. Pass ignore_unknown_fields=True to read files written
# with a newer minor version of the schema.
with open("phenopacket.json") as f:
    phenopacket = Parse(f.read(), Phenopacket())

# Build one and write it as JSON.
subject = Individual(id="Zaphod", sex="MALE", date_of_birth=Timestamp(seconds=-123456798))
phenopacket = Phenopacket(
    id="PPKT:1",
    subject=subject,
    phenotypic_features=[
        PhenotypicFeature(type=OntologyClass(id="HG2G:00001", label="Hoopy")),
        PhenotypicFeature(type=OntologyClass(id="HG2G:00002", label="Frood")),
    ],
)
print(MessageToJson(phenopacket))
```

`phenopackets` and `phenopackets.schema.v2` re-export every v2 message and enum. The generated modules are:

| Module                                      | Protobuf package                  |
|---------------------------------------------|-----------------------------------|
| `phenopackets.schema.v2.phenopackets_pb2`   | `org.phenopackets.schema.v2`      |
| `phenopackets.schema.v2.core.*_pb2`         | `org.phenopackets.schema.v2.core` |
| `phenopackets.vrsatile.v1.vrsatile_pb2`     | `org.ga4gh.vrsatile.v1`           |
| `phenopackets.vrs.v1.vrs_pb2`               | `org.ga4gh.vrs.v1`                |
| `phenopackets.schema.v1.*_pb2`              | `org.phenopackets.schema.v1`      |

## Development

The `*_pb2` modules aren't checked in. A build hook (`hatch_build.py`) generates them from `../proto`
with [Buf](https://buf.build) whenever the package is built from a git checkout. Buf comes from the
`buf-bin` build dependency, so you only need [uv](https://docs.astral.sh/uv/) and network access
(the protoc plugins run on buf.build):

```bash
cd python
uv sync              # creates .venv, generates the code and installs the package in editable mode
uv run pytest        # run the tests
uv build             # build dist/*.tar.gz and dist/*.whl (the wheel is built from the sdist)
```

`uv sync` and `uv run` regenerate the code when a `.proto` file changes. To force it, run
`uv sync --reinstall-package phenopackets`.

The sdist contains the generated modules, so building a wheel from it needs neither Buf nor the
`.proto` files.

### Releasing

All the libraries in the repository share one version, kept in the `VERSION` file at the repository root. Don't edit
`version` in `pyproject.toml`: run `python3 scripts/version.py set X.Y.Z` from the repository root, commit, and push a
`vX.Y.Z` tag. Then build and publish from the tagged commit:

```bash
uv build
uv publish --publish-url https://test.pypi.org/legacy/   # TestPyPI
uv publish                                               # PyPI
```

The `Python` GitHub workflow has a `publish` job that does this on a release tag, but it is commented out for now.
