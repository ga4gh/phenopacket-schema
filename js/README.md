# phenopackets

TypeScript/JavaScript bindings for the [GA4GH Phenopacket Schema](https://phenopacket-schema.readthedocs.io), generated
from the schema's [protobuf definitions](https://github.com/phenopackets/phenopacket-schema/tree/master/proto) with
[protobuf-es](https://github.com/bufbuild/protobuf-es). Works in Node.js (22+), browsers and bundlers. ESM only.

```bash
npm install phenopackets @bufbuild/protobuf
```

## Usage

Each message has a TypeScript type (`Phenopacket`) and a schema (`PhenopacketSchema`) that you pass to the
`@bufbuild/protobuf` functions. JSON follows the canonical protobuf JSON mapping, so it's the same JSON the Java, Python
and Rust libraries read and write.

```ts
import { create, fromJsonString, toJsonString, toBinary } from "@bufbuild/protobuf";
import { PhenopacketSchema, Sex, type Phenopacket } from "phenopackets";

// Read a phenopacket from JSON. Pass { ignoreUnknownFields: true } to read files written with a
// newer minor version of the schema.
const phenopacket: Phenopacket = fromJsonString(PhenopacketSchema, json);

// Build one and write it as JSON or binary protobuf.
const created = create(PhenopacketSchema, {
  id: "PPKT:1",
  subject: { id: "Zaphod", sex: Sex.MALE },
  phenotypicFeatures: [{ type: { id: "HP:0001250", label: "Seizure" } }],
});
console.log(toJsonString(PhenopacketSchema, created, { prettySpaces: 2 }));
const bytes = toBinary(PhenopacketSchema, created);
```

| Import                                                   | Contents                                     |
|----------------------------------------------------------|----------------------------------------------|
| `phenopackets`                                           | Schema v2, plus the VRS and VRSATILE messages |
| `phenopackets/v1`                                        | Schema v1                                    |
| `phenopackets/gen/phenopackets/schema/v2/core/base_pb`   | A single generated module (any `.proto` path) |

## Development

```bash
cd js
npm install
npm run build   # generates src/gen/ from ../proto with Buf, then compiles to dist/
npm test        # tests dist/ against the shared examples in ../examples
```

The Buf CLI and the protoc-gen-es plugin are npm devDependencies, so no other tools or network access to buf.build are
needed. `src/gen/` and `dist/` are not checked in. `npm pack` and `npm publish` run the build first.

### Releasing

All the libraries in the repository share one version, kept in the `VERSION` file at the repository root. Don't edit
`version` in `package.json`: run `python3 scripts/version.py set X.Y.Z` from the repository root, commit, and push a
`vX.Y.Z` tag. Then publish from the tagged commit:

```bash
cd js
npm publish        # runs the build first (prepack)
```

The `JS` GitHub workflow has a `publish` job that does this on a release tag, but it is commented out for now.
