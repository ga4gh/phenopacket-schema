//! Generates the Rust types (prost) and their canonical protobuf JSON serde impls (pbjson) from
//! the schema's .proto files. The .proto files are compiled with protox, so no protoc is needed.

use std::env;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};

use prost::Message;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let proto_root = proto_root();
    println!("cargo:rerun-if-changed={}", proto_root.display());

    let mut proto_files = Vec::new();
    find_protos(&proto_root, &mut proto_files)?;
    proto_files.sort();
    for file in &proto_files {
        println!("cargo:rerun-if-changed={}", file.display());
    }

    let descriptors = protox::compile(&proto_files, [&proto_root])?;
    let descriptor_bytes = descriptors.encode_to_vec();

    prost_build::Config::new()
        // Use pbjson-types for the well-known types (e.g. Timestamp), which serialise to canonical
        // JSON (RFC 3339 strings etc.), instead of prost-types.
        .compile_well_known_types()
        .extern_path(".google.protobuf", "::pbjson_types")
        .compile_fds(descriptors)?;

    // Serde impls that follow the canonical protobuf JSON mapping (lowerCamelCase field names, enums
    // as strings, ...). Deriving serde directly on the prost types would not produce that format.
    pbjson_build::Builder::new()
        .register_descriptors(&descriptor_bytes)?
        .build(&[".org"])?;

    Ok(())
}

/// The schema's .proto files: ../proto when building inside the phenopacket-schema repository, or
/// the copy in proto/ that is shipped in the published crate.
fn proto_root() -> PathBuf {
    let manifest_dir = PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap());
    let repo_root = manifest_dir.parent().unwrap();
    if repo_root.join("buf.yaml").is_file() && repo_root.join("proto").is_dir() {
        repo_root.join("proto")
    } else {
        manifest_dir.join("proto")
    }
}

fn find_protos(dir: &Path, found: &mut Vec<PathBuf>) -> io::Result<()> {
    for entry in fs::read_dir(dir)? {
        let path = entry?.path();
        if path.is_dir() {
            find_protos(&path, found)?;
        } else if path.extension().is_some_and(|ext| ext == "proto") {
            found.push(path);
        }
    }
    Ok(())
}
