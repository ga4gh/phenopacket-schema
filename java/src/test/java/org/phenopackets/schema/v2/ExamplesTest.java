package org.phenopackets.schema.v2;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.google.protobuf.util.JsonFormat;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;
import org.phenopackets.schema.v2.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Round-trips the example phenopackets in {@code examples/v2.0/} at the root of the repository, which the Python,
 * Rust and JS libraries' tests read too. Every {@code *.json} file there is tested, so a new example is picked up
 * without changing this class.
 */
public class ExamplesTest {

    // Maven runs the tests from the java/ directory.
    private static final Path EXAMPLES = Path.of("..", "examples", "v2.0");

    private static final ObjectMapper MAPPER = new ObjectMapper();

    // public: the tests run inside the org.phenopackets.schema module, which JUnit can only call public methods in.
    public static List<Path> examples() throws IOException {
        try (Stream<Path> files = Files.list(EXAMPLES)) {
            List<Path> examples = files.filter(path -> path.toString().endsWith(".json")).sorted().collect(Collectors.toList());
            assertFalse(examples.isEmpty(), "No example phenopackets found in " + EXAMPLES.toAbsolutePath());
            return examples;
        }
    }

    private static Phenopacket readExample(Path path) throws IOException {
        Phenopacket.Builder builder = Phenopacket.newBuilder();
        // The default parser rejects unknown fields, so this also checks every field in the file is in the schema.
        JsonFormat.parser().merge(Files.readString(path, StandardCharsets.UTF_8), builder);
        return builder.build();
    }

    @ParameterizedTest
    @MethodSource("examples")
    public void jsonRoundTrip(Path path) throws IOException {
        Phenopacket phenopacket = readExample(path);

        Phenopacket.Builder builder = Phenopacket.newBuilder();
        JsonFormat.parser().merge(JsonFormat.printer().print(phenopacket), builder);

        assertEquals(phenopacket, builder.build());
    }

    @ParameterizedTest
    @MethodSource("examples")
    public void binaryRoundTrip(Path path) throws IOException {
        Phenopacket phenopacket = readExample(path);

        assertEquals(phenopacket, Phenopacket.parseFrom(phenopacket.toByteArray()));
    }

    /**
     * The examples are written in the canonical protobuf JSON form (lowerCamelCase field names, enums as names, no
     * default values, RFC 3339 timestamps in UTC), so printing one must give back the same JSON document.
     */
    @ParameterizedTest
    @MethodSource("examples")
    public void printsTheSameJson(Path path) throws IOException {
        Phenopacket phenopacket = readExample(path);

        JsonNode expected = MAPPER.readTree(path.toFile());
        JsonNode actual = MAPPER.readTree(JsonFormat.printer().print(phenopacket));

        assertEquals(expected, actual);
    }

    // The same checks as the Python, Rust and JS tests make on these two examples.

    @Test
    public void covid19() throws IOException {
        Phenopacket phenopacket = readExample(EXAMPLES.resolve("covid19.json"));

        assertEquals("P123542", phenopacket.getSubject().getId());
        assertEquals(11, phenopacket.getPhenotypicFeaturesCount());
        assertEquals(2, phenopacket.getMeasurementsCount());
        assertEquals("NCIT:C113237", phenopacket.getMeasurements(0).getAssay().getId());
        assertEquals("LOINC:26474-7", phenopacket.getMeasurements(1).getAssay().getId());
        assertEquals("MONDO:0005015", phenopacket.getDiseases(0).getTerm().getId());
        assertEquals("cardiomyopathy", phenopacket.getDiseases(1).getTerm().getLabel());
        assertTrue(phenopacket.getDiseases(2).getOnset().hasTimestamp());
    }

    @Test
    public void mcahs1() throws IOException {
        Phenopacket phenopacket = readExample(EXAMPLES.resolve("mcahs1.json"));

        assertEquals("proband A", phenopacket.getSubject().getId());
        assertEquals(Sex.FEMALE, phenopacket.getSubject().getSex());
        Interpretation interpretation = phenopacket.getInterpretations(0);
        assertEquals(Interpretation.ProgressStatus.SOLVED, interpretation.getProgressStatus());
        assertEquals("Bethlem myopathy 1", interpretation.getDiagnosis().getDisease().getLabel());
        VariantInterpretation variantInterpretation = interpretation.getDiagnosis().getGenomicInterpretations(0).getVariantInterpretation();
        assertEquals(AcmgPathogenicityClassification.PATHOGENIC, variantInterpretation.getAcmgPathogenicityClassification());
        assertEquals("GENO:0000135", variantInterpretation.getVariationDescriptor().getAllelicState().getId());
    }
}
