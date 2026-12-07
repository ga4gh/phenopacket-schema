"""Python bindings for the GA4GH Phenopacket Schema.

The modules are generated from the schema's .proto files with protoc's Python generator, so every
message is a ``google.protobuf.message.Message`` and works with ``google.protobuf.json_format``.

The v2 building blocks (and the VRS/VRSATILE messages) are re-exported here for backward
compatibility with ``[2.0.0, 2.0.2.post1]``, where they were imported as::

    import phenopackets as pp2
    phenopacket = pp2.Phenopacket()

``phenopackets.schema.v2`` exports the same names. The generated modules themselves are under
``phenopackets.schema.v1``, ``phenopackets.schema.v2``, ``phenopackets.vrs.v1`` and
``phenopackets.vrsatile.v1``.
"""

from importlib import metadata as _metadata

from .schema.v2.core.base_pb2 import *
from .schema.v2.core.biosample_pb2 import *
from .schema.v2.core.disease_pb2 import *
from .schema.v2.core.genome_pb2 import *
from .schema.v2.core.individual_pb2 import *
from .schema.v2.core.interpretation_pb2 import *
from .schema.v2.core.measurement_pb2 import *
from .schema.v2.core.medical_action_pb2 import *
from .schema.v2.core.meta_data_pb2 import *
from .schema.v2.core.pedigree_pb2 import *
from .schema.v2.core.phenotypic_feature_pb2 import *
from .schema.v2.phenopackets_pb2 import *
from .vrs.v1.vrs_pb2 import *
from .vrsatile.v1.vrsatile_pb2 import *

try:
    __version__ = _metadata.version("phenopackets")
except _metadata.PackageNotFoundError:  # not installed, e.g. src/ on sys.path
    __version__ = "unknown"
