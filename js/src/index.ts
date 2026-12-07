/**
 * TypeScript/JavaScript bindings for the GA4GH Phenopacket Schema v2, generated with protobuf-es.
 *
 * Every message has a `...Schema` descriptor to use with the `@bufbuild/protobuf` functions
 * (`create`, `fromJsonString`, `toJsonString`, `fromBinary`, `toBinary`, `equals`, ...), and a
 * type with the message's name.
 *
 * The VRS and VRSATILE messages used by v2 are exported too. The v1 schema is in `phenopackets/v1`,
 * and each generated module is also available as `phenopackets/gen/<proto path without .proto>_pb`, e.g.
 * `phenopackets/gen/ga4gh/vrs/v1/vrs_pb`.
 */
export * from "./gen/phenopackets/schema/v2/phenopackets_pb.js";
export * from "./gen/phenopackets/schema/v2/core/base_pb.js";
export * from "./gen/phenopackets/schema/v2/core/biosample_pb.js";
export * from "./gen/phenopackets/schema/v2/core/disease_pb.js";
export * from "./gen/phenopackets/schema/v2/core/genome_pb.js";
export * from "./gen/phenopackets/schema/v2/core/individual_pb.js";
export * from "./gen/phenopackets/schema/v2/core/interpretation_pb.js";
export * from "./gen/phenopackets/schema/v2/core/measurement_pb.js";
export * from "./gen/phenopackets/schema/v2/core/medical_action_pb.js";
export * from "./gen/phenopackets/schema/v2/core/meta_data_pb.js";
export * from "./gen/phenopackets/schema/v2/core/pedigree_pb.js";
export * from "./gen/phenopackets/schema/v2/core/phenotypic_feature_pb.js";
export * from "./gen/ga4gh/vrsatile/v1/vrsatile_pb.js";
export * from "./gen/ga4gh/vrs/v1/vrs_pb.js";
