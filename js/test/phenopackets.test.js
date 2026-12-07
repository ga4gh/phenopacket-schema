// Tests the built package (dist/) through its own package exports. Run `npm run build` first.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";

import { create, equals, fromBinary, fromJsonString, toBinary, toJson, toJsonString } from "@bufbuild/protobuf";
import { timestampFromDate } from "@bufbuild/protobuf/wkt";

import {
  AcmgPathogenicityClassification,
  Interpretation_ProgressStatus,
  PhenopacketSchema,
  Sex,
  VariationDescriptorSchema,
} from "phenopackets";
import { PhenopacketSchema as PhenopacketV1Schema } from "phenopackets/v1";
import { AlleleSchema } from "phenopackets/gen/ga4gh/vrs/v1/vrs_pb";

// Example phenopackets shared by the Java, Rust, Python and JS tests. Every *.json file there is tested, so a new
// example is picked up without changing this file.
const EXAMPLES = new URL("../../examples/v2.0/", import.meta.url);
const exampleNames = readdirSync(EXAMPLES).filter((name) => name.endsWith(".json")).sort();
const readExampleJson = (name) => readFileSync(new URL(name, EXAMPLES), "utf8");
// fromJsonString rejects unknown fields, so this also checks every field in the file is in the schema.
const readExample = (name) => fromJsonString(PhenopacketSchema, readExampleJson(name));

test("JSON round trip uses the canonical protobuf JSON mapping", () => {
  const phenopacket = create(PhenopacketSchema, {
    id: "PPKT:1",
    subject: {
      id: "Zaphod",
      sex: Sex.MALE,
      timeAtLastEncounter: {
        element: { case: "timestamp", value: timestampFromDate(new Date("2023-04-14T14:41:37Z")) },
      },
    },
    phenotypicFeatures: [
      { type: { id: "HG2G:00001", label: "Hoopy" } },
      { type: { id: "HG2G:00002", label: "Frood" } },
    ],
  });

  const json = toJson(PhenopacketSchema, phenopacket);
  assert.equal(json.subject.sex, "MALE");
  assert.equal(json.subject.timeAtLastEncounter.timestamp, "2023-04-14T14:41:37Z");
  assert.deepEqual(json.phenotypicFeatures[1].type, { id: "HG2G:00002", label: "Frood" });

  const parsed = fromJsonString(PhenopacketSchema, toJsonString(PhenopacketSchema, phenopacket));
  assert.ok(equals(PhenopacketSchema, parsed, phenopacket));
});

test("parses covid19.json", () => {
  const phenopacket = readExample("covid19.json");
  assert.equal(phenopacket.subject.id, "P123542");
  assert.equal(phenopacket.phenotypicFeatures.length, 11);
  assert.equal(phenopacket.measurements.length, 2);
  assert.equal(phenopacket.measurements[0].assay.id, "NCIT:C113237");
  assert.equal(phenopacket.measurements[1].assay.id, "LOINC:26474-7");
  assert.equal(phenopacket.diseases[0].term.id, "MONDO:0005015");
  assert.equal(phenopacket.diseases[1].term.label, "cardiomyopathy");
  assert.equal(phenopacket.diseases[2].onset.element.case, "timestamp");
});

test("parses mcahs1.json", () => {
  const phenopacket = readExample("mcahs1.json");
  assert.equal(phenopacket.subject.id, "proband A");
  assert.equal(phenopacket.subject.sex, Sex.FEMALE);
  const interpretation = phenopacket.interpretations[0];
  assert.equal(interpretation.progressStatus, Interpretation_ProgressStatus.SOLVED);
  assert.equal(interpretation.diagnosis.disease.label, "Bethlem myopathy 1");
  const call = interpretation.diagnosis.genomicInterpretations[0].call;
  assert.equal(call.case, "variantInterpretation");
  assert.equal(call.value.acmgPathogenicityClassification, AcmgPathogenicityClassification.PATHOGENIC);
  assert.equal(call.value.variationDescriptor.allelicState.id, "GENO:0000135");
});

test("examples found", () => {
  assert.ok(exampleNames.length > 0, `No example phenopackets found in ${EXAMPLES.pathname}`);
});

for (const name of exampleNames) {
  test(`${name}: JSON round trip`, () => {
    const phenopacket = readExample(name);
    const parsed = fromJsonString(PhenopacketSchema, toJsonString(PhenopacketSchema, phenopacket));
    assert.ok(equals(PhenopacketSchema, parsed, phenopacket));
  });

  test(`${name}: binary round trip`, () => {
    const phenopacket = readExample(name);
    assert.ok(equals(PhenopacketSchema, fromBinary(PhenopacketSchema, toBinary(PhenopacketSchema, phenopacket)), phenopacket));
  });

  // The examples are canonical protobuf JSON (lowerCamelCase names, enums as names, no default values, RFC 3339
  // timestamps in UTC), so printing one must give back the same JSON document.
  test(`${name}: prints the same JSON`, () => {
    assert.deepStrictEqual(toJson(PhenopacketSchema, readExample(name)), JSON.parse(readExampleJson(name)));
  });
}

test("package entry points", () => {
  assert.equal(PhenopacketSchema.typeName, "org.phenopackets.schema.v2.Phenopacket");
  assert.equal(PhenopacketV1Schema.typeName, "org.phenopackets.schema.v1.Phenopacket");
  assert.equal(VariationDescriptorSchema.typeName, "org.ga4gh.vrsatile.v1.VariationDescriptor");
  assert.equal(AlleleSchema.typeName, "org.ga4gh.vrs.v1.Allele");
});
