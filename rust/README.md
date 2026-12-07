# phenopacket-schema

Rust bindings for the [GA4GH Phenopacket Schema](https://phenopacket-schema.readthedocs.io).

The types are generated from the schema's [protobuf definitions](https://github.com/phenopackets/phenopacket-schema/tree/master/proto)
with [prost](https://docs.rs/prost). They implement serde's `Serialize` and `Deserialize` following the
canonical [protobuf JSON mapping](https://protobuf.dev/programming-guides/json/) (via [pbjson](https://docs.rs/pbjson)),
so they read and write the same JSON as the Java, Python and JS libraries.

Requires Rust 1.82 or newer. The crate is not on crates.io yet, so use it from git:

```toml
[dependencies]
phenopacket-schema = { git = "https://github.com/phenopackets/phenopacket-schema" }
prost = "0.14"
serde_json = "1"
```

## Usage

```rust
use phenopacket_schema::org::phenopackets::schema::v2::Phenopacket;
use prost::Message;

let json = std::fs::read_to_string("phenopacket.json")?;
let phenopacket: Phenopacket = serde_json::from_str(&json)?;

let json = serde_json::to_string_pretty(&phenopacket)?; // JSON
let bytes = phenopacket.encode_to_vec();                // binary protobuf
let decoded = Phenopacket::decode(bytes.as_slice())?;
```

The modules follow the protobuf packages: `org::phenopackets::schema::v2` (and `::core`), `org::phenopackets::schema::v1`
(and `::core`), `org::ga4gh::vrs::v1` and `org::ga4gh::vrsatile::v1`.

Timestamps are written with a `+00:00` UTC offset rather than `Z`. Both are valid RFC 3339 and are read by every
implementation.

## Development

Building needs only Cargo. The `.proto` files are compiled by `build.rs` with [protox](https://docs.rs/protox), a
pure-Rust protobuf compiler, so `protoc` isn't required.

```bash
cd rust
cargo test
```

All the libraries in the repository share one version, kept in the `VERSION` file at the repository root. Don't edit
`version` in `Cargo.toml`: run `python3 scripts/version.py set X.Y.Z` from the repository root.

Inside the repository, `build.rs` reads the schema from `../proto`. Cargo can't package files from outside the
crate directory, so copy the schema into the crate before packaging or publishing:

```bash
rm -rf proto && cp -r ../proto proto
cargo package    # or: cargo publish
```

`rust/proto/` is gitignored. The published crate's `build.rs` uses that copy.

The `Rust` GitHub workflow has a `publish` job that does this on a release tag, using crates.io trusted publishing,
but it is commented out for now.
