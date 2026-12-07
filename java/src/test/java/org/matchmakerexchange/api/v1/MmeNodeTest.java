package org.matchmakerexchange.api.v1;

import org.junit.jupiter.api.Test;
import org.phenopackets.schema.v1.core.Individual;
import org.phenopackets.schema.v1.core.OntologyClass;
import org.phenopackets.schema.v1.core.PhenotypicFeature;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * Checks that an API defined outside the schema (src/test/proto/mme.proto) can be built from the phenopacket
 * building blocks.
 *
 * @author Jules Jacobsen <j.jacobsen@qmul.ac.uk>
 */
public class MmeNodeTest {

    @Test
    public void composesPhenopacketBuildingBlocks() throws Exception {
        MmePatient patient = MmePatient.newBuilder()
                .setIndividual(Individual.newBuilder().setId("patient1"))
                .addFeatures(PhenotypicFeature.newBuilder()
                        .setType(OntologyClass.newBuilder().setId("HP:0001250").setLabel("Seizure")))
                .build();
        MmeMatchRequest request = MmeMatchRequest.newBuilder().setPatient(patient).build();

        MmeMatchRequest parsed = MmeMatchRequest.parseFrom(request.toByteArray());
        assertEquals(request, parsed);
        assertEquals("HP:0001250", parsed.getPatient().getFeatures(0).getType().getId());
    }
}
