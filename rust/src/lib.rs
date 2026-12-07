//! Rust bindings for the [GA4GH Phenopacket Schema](https://phenopacket-schema.readthedocs.io).
//!
//! The types are generated from the schema's protobuf definitions with
//! [prost](https://docs.rs/prost), and implement serde's `Serialize`/`Deserialize` following the
//! canonical [protobuf JSON mapping](https://protobuf.dev/programming-guides/json/) (generated with
//! [pbjson](https://docs.rs/pbjson)), so they read and write the same JSON as the Java, Python and JS
//! libraries.
//!
//! ```
//! use phenopacket_schema::org::phenopackets::schema::v2::core::{Individual, OntologyClass, PhenotypicFeature, Sex};
//! use phenopacket_schema::org::phenopackets::schema::v2::Phenopacket;
//! use prost::Message;
//!
//! let phenopacket = Phenopacket {
//!     id: "PPKT:1".into(),
//!     subject: Some(Individual { id: "Zaphod".into(), sex: Sex::Male.into(), ..Default::default() }),
//!     phenotypic_features: vec![PhenotypicFeature {
//!         r#type: Some(OntologyClass { id: "HP:0001250".into(), label: "Seizure".into() }),
//!         ..Default::default()
//!     }],
//!     ..Default::default()
//! };
//!
//! // JSON
//! let json = serde_json::to_string(&phenopacket).unwrap();
//! assert!(json.contains(r#""phenotypicFeatures":[{"type":{"id":"HP:0001250""#));
//! assert!(json.contains(r#""sex":"MALE""#));
//! assert_eq!(serde_json::from_str::<Phenopacket>(&json).unwrap(), phenopacket);
//!
//! // Protobuf binary
//! let bytes = phenopacket.encode_to_vec();
//! assert_eq!(Phenopacket::decode(bytes.as_slice()).unwrap(), phenopacket);
//! ```

/// The generated modules, laid out by protobuf package, e.g. `org.phenopackets.schema.v2.core`
/// is [`org::phenopackets::schema::v2::core`].
#[allow(clippy::empty_docs, clippy::large_enum_variant)] // generated code
pub mod org {
    pub mod ga4gh {
        pub mod vrs {
            pub mod v1 {
                include!(concat!(env!("OUT_DIR"), "/org.ga4gh.vrs.v1.rs"));
                include!(concat!(env!("OUT_DIR"), "/org.ga4gh.vrs.v1.serde.rs"));
            }
        }
        pub mod vrsatile {
            pub mod v1 {
                include!(concat!(env!("OUT_DIR"), "/org.ga4gh.vrsatile.v1.rs"));
                include!(concat!(env!("OUT_DIR"), "/org.ga4gh.vrsatile.v1.serde.rs"));
            }
        }
    }
    pub mod phenopackets {
        pub mod schema {
            pub mod v1 {
                pub mod core {
                    include!(concat!(
                        env!("OUT_DIR"),
                        "/org.phenopackets.schema.v1.core.rs"
                    ));
                    include!(concat!(
                        env!("OUT_DIR"),
                        "/org.phenopackets.schema.v1.core.serde.rs"
                    ));
                }
                include!(concat!(env!("OUT_DIR"), "/org.phenopackets.schema.v1.rs"));
                include!(concat!(
                    env!("OUT_DIR"),
                    "/org.phenopackets.schema.v1.serde.rs"
                ));
            }
            pub mod v2 {
                pub mod core {
                    include!(concat!(
                        env!("OUT_DIR"),
                        "/org.phenopackets.schema.v2.core.rs"
                    ));
                    include!(concat!(
                        env!("OUT_DIR"),
                        "/org.phenopackets.schema.v2.core.serde.rs"
                    ));
                }
                include!(concat!(env!("OUT_DIR"), "/org.phenopackets.schema.v2.rs"));
                include!(concat!(
                    env!("OUT_DIR"),
                    "/org.phenopackets.schema.v2.serde.rs"
                ));
            }
        }
    }
}

#[cfg(test)]
mod test {
    use std::path::PathBuf;

    use pbjson_types::Timestamp;
    use prost::Message;

    use crate::org::phenopackets::schema::v2::core::interpretation::ProgressStatus;
    use crate::org::phenopackets::schema::v2::core::time_element::Element;
    use crate::org::phenopackets::schema::v2::core::{
        AcmgPathogenicityClassification, Individual, OntologyClass, PhenotypicFeature, Sex,
        TimeElement,
    };
    use crate::org::phenopackets::schema::v2::Phenopacket;

    /// Example phenopackets shared by the Java, Rust, Python and JS tests.
    fn read_example(name: &str) -> Phenopacket {
        let path = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("../examples/v2.0")
            .join(name);
        let json =
            std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
        serde_json::from_str(&json).unwrap_or_else(|e| panic!("{}: {e}", path.display()))
    }

    #[test]
    fn json_round_trip() {
        let individual = Individual {
            id: "subject1".to_string(),
            sex: Sex::Male.into(),
            time_at_last_encounter: Some(TimeElement {
                element: Some(Element::Timestamp(Timestamp {
                    seconds: 1681483297,
                    nanos: 0,
                })),
            }),
            ..Default::default()
        };

        let phenopacket = Phenopacket {
            id: "example1".to_string(),
            subject: Some(individual),
            phenotypic_features: vec![PhenotypicFeature {
                r#type: Some(OntologyClass {
                    id: "HP:0000001".to_string(),
                    label: "Phenotypic abnormality".to_string(),
                }),
                ..Default::default()
            }],
            ..Default::default()
        };

        let json = serde_json::to_value(&phenopacket).unwrap();
        // Canonical protobuf JSON: lowerCamelCase names, enums as names, timestamps as RFC 3339.
        assert_eq!(json["subject"]["sex"], "MALE");
        // pbjson-types writes UTC as "+00:00" rather than the "Z" that Java and Python write. Both are
        // valid RFC 3339 and every implementation parses either; this fails if pbjson switches to "Z".
        assert_eq!(
            json["subject"]["timeAtLastEncounter"]["timestamp"],
            "2023-04-14T14:41:37+00:00"
        );
        assert_eq!(json["phenotypicFeatures"][0]["type"]["id"], "HP:0000001");

        assert_eq!(
            serde_json::from_value::<Phenopacket>(json).unwrap(),
            phenopacket
        );
    }

    #[test]
    fn parse_covid19() {
        let phenopacket = read_example("covid19.json");
        assert_eq!(phenopacket.subject.as_ref().unwrap().id, "P123542");
        assert_eq!(phenopacket.phenotypic_features.len(), 11);
        assert_eq!(phenopacket.measurements.len(), 2);
        assert_eq!(
            phenopacket.measurements[0].assay.as_ref().unwrap().id,
            "NCIT:C113237"
        );
        assert_eq!(
            phenopacket.measurements[1].assay.as_ref().unwrap().id,
            "LOINC:26474-7"
        );
        assert_eq!(
            phenopacket.diseases[0].term.as_ref().unwrap().id,
            "MONDO:0005015"
        );
        assert_eq!(
            phenopacket.diseases[1].term.as_ref().unwrap().label,
            "cardiomyopathy"
        );
        let onset = phenopacket.diseases[2].onset.as_ref().unwrap();
        assert!(matches!(onset.element, Some(Element::Timestamp(_))));
    }

    #[test]
    fn parse_mcahs1() {
        let phenopacket = read_example("mcahs1.json");
        let subject = phenopacket.subject.as_ref().unwrap();
        assert_eq!(subject.id, "proband A");
        assert_eq!(subject.sex(), Sex::Female);
        let interpretation = &phenopacket.interpretations[0];
        assert_eq!(interpretation.progress_status(), ProgressStatus::Solved);
        let diagnosis = interpretation.diagnosis.as_ref().unwrap();
        assert_eq!(
            diagnosis.disease.as_ref().unwrap().label,
            "Bethlem myopathy 1"
        );
        let variant_interpretation = diagnosis.genomic_interpretations[0].call.as_ref().unwrap();
        let crate::org::phenopackets::schema::v2::core::genomic_interpretation::Call::VariantInterpretation(vi) =
            variant_interpretation
        else {
            panic!("expected a variant interpretation, got {variant_interpretation:?}");
        };
        assert_eq!(
            vi.acmg_pathogenicity_classification(),
            AcmgPathogenicityClassification::Pathogenic
        );
        let allelic_state = vi
            .variation_descriptor
            .as_ref()
            .unwrap()
            .allelic_state
            .as_ref()
            .unwrap();
        assert_eq!(allelic_state.id, "GENO:0000135");
    }

    /// Every `*.json` example, so a new one is picked up without changing these tests.
    fn example_files() -> Vec<PathBuf> {
        let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../examples/v2.0");
        let mut files: Vec<PathBuf> = std::fs::read_dir(&dir)
            .unwrap_or_else(|e| panic!("{}: {e}", dir.display()))
            .map(|entry| entry.unwrap().path())
            .filter(|path| path.extension().is_some_and(|ext| ext == "json"))
            .collect();
        files.sort();
        assert!(
            !files.is_empty(),
            "No example phenopackets found in {}",
            dir.display()
        );
        files
    }

    /// Runs `check` on every example and reports all the failures together.
    fn check_examples(check: impl Fn(&str, Phenopacket) -> Result<(), String>) {
        let failures: Vec<String> = example_files()
            .iter()
            .filter_map(|path| {
                let name = path.file_name().unwrap().to_string_lossy();
                check(&name, read_example(&name))
                    .err()
                    .map(|e| format!("{name}: {e}"))
            })
            .collect();
        assert!(failures.is_empty(), "\n{}", failures.join("\n"));
    }

    #[test]
    fn examples_json_round_trip() {
        check_examples(|_, phenopacket| {
            let json = serde_json::to_string(&phenopacket).unwrap();
            let parsed: Phenopacket = serde_json::from_str(&json).map_err(|e| e.to_string())?;
            (parsed == phenopacket)
                .then_some(())
                .ok_or("changed after a JSON round trip".into())
        });
    }

    #[test]
    fn examples_binary_round_trip() {
        check_examples(|_, phenopacket| {
            let parsed = Phenopacket::decode(phenopacket.encode_to_vec().as_slice())
                .map_err(|e| e.to_string())?;
            (parsed == phenopacket)
                .then_some(())
                .ok_or("changed after a binary round trip".into())
        });
    }

    /// The examples are canonical protobuf JSON (lowerCamelCase names, enums as names, no default values,
    /// RFC 3339 timestamps in UTC), so printing one must give back the same JSON document.
    ///
    /// The one accepted difference: pbjson-types writes UTC timestamps as `+00:00` where the canonical form
    /// (and the Java, Python and JS libraries) write `Z`. Both are valid RFC 3339 and every library reads either.
    #[test]
    fn examples_print_the_same_json() {
        let dir = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../examples/v2.0");
        check_examples(|name, phenopacket| {
            let expected: serde_json::Value =
                serde_json::from_str(&std::fs::read_to_string(dir.join(name)).unwrap()).unwrap();
            let actual = serde_json::to_value(&phenopacket).unwrap();
            let mut differences = Vec::new();
            json_differences("", &actual, &expected, &mut differences);
            if differences.is_empty() {
                Ok(())
            } else {
                Err(differences.join("\n  "))
            }
        });
    }

    /// Lists where two JSON documents differ, e.g. `.diseases[2].onset.timestamp: "..." != "..."`.
    fn json_differences(
        path: &str,
        actual: &serde_json::Value,
        expected: &serde_json::Value,
        out: &mut Vec<String>,
    ) {
        use serde_json::Value;
        match (actual, expected) {
            (Value::Object(a), Value::Object(e)) => {
                let keys: std::collections::BTreeSet<&String> = a.keys().chain(e.keys()).collect();
                for key in keys {
                    let (a, e) = (
                        a.get(key).unwrap_or(&Value::Null),
                        e.get(key).unwrap_or(&Value::Null),
                    );
                    json_differences(&format!("{path}.{key}"), a, e, out);
                }
            }
            (Value::Array(a), Value::Array(e)) if a.len() == e.len() => {
                for (i, (a, e)) in a.iter().zip(e).enumerate() {
                    json_differences(&format!("{path}[{i}]"), a, e, out);
                }
            }
            // pbjson's "2020-03-17T00:00:00+00:00" for the canonical "2020-03-17T00:00:00Z" (see above).
            (Value::String(a), Value::String(e))
                if a.strip_suffix("+00:00").is_some()
                    && a.strip_suffix("+00:00") == e.strip_suffix('Z') => {}
            (a, e) if a != e => out.push(format!("{path}: printed {a}, expected {e}")),
            _ => {}
        }
    }
}
