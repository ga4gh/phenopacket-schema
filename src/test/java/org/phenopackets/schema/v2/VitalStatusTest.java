package org.phenopackets.schema.v2;

import com.google.protobuf.util.JsonFormat;
import org.junit.jupiter.api.Test;
import org.phenopackets.schema.v2.core.VitalStatus;

import java.io.IOException;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;

public class VitalStatusTest {

    @Test
    public void preservesExplicitZeroSurvivalTime() throws IOException {
        VitalStatus absent = VitalStatus.getDefaultInstance();
        VitalStatus zero = VitalStatus.newBuilder().setSurvivalTimeInDays(0).build();

        assertNotEquals(absent, zero);
        assertEquals(absent, VitalStatus.parseFrom(absent.toByteArray()));
        assertEquals(zero, VitalStatus.parseFrom(zero.toByteArray()));

        JsonFormat.Printer printer = JsonFormat.printer().omittingInsignificantWhitespace();
        assertEquals("{}", printer.print(absent));
        String zeroJson = printer.print(zero);
        assertEquals("{\"survivalTimeInDays\":0}", zeroJson);

        VitalStatus.Builder parsed = VitalStatus.newBuilder();
        JsonFormat.parser().merge(zeroJson, parsed);
        assertEquals(zero, parsed.build());
    }
}
