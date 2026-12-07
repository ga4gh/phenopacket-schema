# phenopacket-schema

Java bindings for the [GA4GH Phenopacket Schema](https://phenopacket-schema.readthedocs.io).

The classes are generated from the schema's [protobuf definitions](https://github.com/phenopackets/phenopacket-schema/tree/master/proto)
with `protoc`'s Java generator. Every message is a standard `protobuf-java` message with a builder, and JSON follows
the canonical [protobuf JSON mapping](https://protobuf.dev/programming-guides/json/), so it's the same JSON the
Python, Rust and JS libraries read and write.

Requires Java 11 or newer. Add the dependency to your `pom.xml`:

```xml
<dependency>
    <groupId>org.phenopackets</groupId>
    <artifactId>phenopacket-schema</artifactId>
    <version>${phenopacket-schema.version}</version>
</dependency>
```

or, with Gradle, `implementation("org.phenopackets:phenopacket-schema:<version>")`.

To convert phenopackets to and from JSON, also add `protobuf-java-util`. Use the same version as the `protobuf-java`
that `phenopacket-schema` depends on (`4.36.2` for this release):

```xml
<dependency>
    <groupId>com.google.protobuf</groupId>
    <artifactId>protobuf-java-util</artifactId>
    <version>${protobuf.version}</version>
</dependency>
```

## Usage

```java
import com.google.protobuf.util.JsonFormat;
import org.phenopackets.schema.v2.Phenopacket;
import org.phenopackets.schema.v2.core.*;

// Build a phenopacket and write it as JSON.
Phenopacket phenopacket = Phenopacket.newBuilder()
        .setId("PPKT:1")
        .setSubject(Individual.newBuilder().setId("Zaphod").setSex(Sex.MALE))
        .addPhenotypicFeatures(PhenotypicFeature.newBuilder()
                .setType(OntologyClass.newBuilder().setId("HP:0001250").setLabel("Seizure")))
        .build();
String json = JsonFormat.printer().print(phenopacket);

// Read a phenopacket from JSON. Add .ignoringUnknownFields() to the parser to read files written with a
// newer minor version of the schema.
Phenopacket.Builder builder = Phenopacket.newBuilder();
JsonFormat.parser().merge(json, builder);
Phenopacket fromJson = builder.build();

// Binary protobuf.
byte[] bytes = phenopacket.toByteArray();
Phenopacket fromBytes = Phenopacket.parseFrom(bytes);
```

For YAML, convert the JSON with Jackson (`jackson-dataformat-yaml`):

```java
String yaml = new YAMLMapper().writeValueAsString(new ObjectMapper().readTree(json));
String jsonFromYaml = new ObjectMapper().writeValueAsString(new YAMLMapper().readTree(yaml));
```

| Java package                      | Protobuf package                  |
|-----------------------------------|-----------------------------------|
| `org.phenopackets.schema.v2`      | `org.phenopackets.schema.v2`      |
| `org.phenopackets.schema.v2.core` | `org.phenopackets.schema.v2.core` |
| `org.ga4gh.vrsatile.v1`           | `org.ga4gh.vrsatile.v1`           |
| `org.ga4gh.vrs.v1`                | `org.ga4gh.vrs.v1`                |
| `org.phenopackets.schema.v1`      | `org.phenopackets.schema.v1`      |
| `org.phenopackets.schema.v1.core` | `org.phenopackets.schema.v1.core` |

The jar is a Java module, `org.phenopackets.schema`, which exports these packages and `requires transitive
com.google.protobuf`.

### Building your own messages on the schema

The jar also contains the schema's `.proto` files (`phenopackets/schema/v2/core/base.proto` and so on), so a Maven
project can import them in its own `.proto` files. The [protobuf-maven-plugin](https://ascopes.github.io/protobuf-maven-plugin/)
puts the `.proto` files in a project's dependencies on the import path, so this works with no extra configuration:

```protobuf
import "phenopackets/schema/v2/core/base.proto";

message CandidateGene {
  org.phenopackets.schema.v2.core.OntologyClass gene = 1;
}
```

[`src/test/proto/mme.proto`](src/test/proto/mme.proto) is a larger example: the Matchmaker Exchange API, built on
the v1 messages.

## Development

The code is generated from `../proto` during the build by the
[protobuf-maven-plugin](https://ascopes.github.io/protobuf-maven-plugin/), which downloads `protoc`, so you only need a
JDK and network access. The [Maven wrapper](https://maven.apache.org/wrapper/) downloads Maven:

```bash
cd java
./mvnw clean install   # on Windows: mvnw.cmd clean install
```

The generated sources go to `target/generated-sources/` and aren't checked in. The tests include `ExamplesTest`, which
round-trips the shared example phenopackets in `../examples` (see the main README).

### Releasing

All the libraries in the repository share one version, kept in the `VERSION` file at the repository root. Don't edit
`<version>` in `pom.xml`: run `python3 scripts/version.py set X.Y.Z` from the repository root, commit, and push a
`vX.Y.Z` tag. Then publish from the tagged commit.

The artefacts are published to Maven Central through the [Central Portal](https://central.sonatype.com). That needs a
Central Portal user token for an account that owns the `org.phenopackets` namespace, and a GPG signing key whose
public key is on a public keyserver. Put the user token in `~/.m2/settings.xml` as a `<server>` with the id `central`:

```xml
<settings>
  <servers>
    <server>
      <id>central</id>
      <username><!-- token username --></username>
      <password><!-- token password --></password>
    </server>
  </servers>
</settings>
```

Then run the `release` profile, which signs the jar, sources jar, Javadoc jar and POM with your local `gpg`, uploads
them as a bundle and publishes it once the Central Portal has validated it:

```bash
cd java
./mvnw clean deploy -DperformRelease=true                    # sign, upload and publish
./mvnw clean deploy -DperformRelease=true -DskipUpload=true  # or just build the signed bundle, to check it
```

`-DskipUpload=true` writes `target/central-publishing/central-bundle.zip` without contacting Central.

The `Java CI with Maven` GitHub workflow has a `publish` job that does this on a release tag, but it is commented out
for now. The comment at the top of `.github/workflows/maven.yml` lists the secrets it needs.
