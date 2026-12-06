.. _rstworking:

=========================
Working with Phenopackets
=========================

The phenopacket schema has been introduced in :ref:`rstschema` and can be considered the source of truth for the
specification. While it is possible to inter-operate with other services using JSON produced from
hand-crafted/alternative implementations, we **strongly** suggest using the schema to compile any required
language implementations.

Example code
~~~~~~~~~~~~
We provide several examples that demonstrate how to work with Phenopackets in Java and C++.
There are also Python examples in the source code test directory. All three language implementations are automatically
produced as part of the build (:ref:`rstjavabuild`).


.. toctree::
   :maxdepth: 1

   Working with Phenopackets in Java <java>
   Working with Phenopackets in Python <python>
   Working with Phenopackets in C++ <cpp>

Rust users can use the separate `phenopackets crate <https://crates.io/crates/phenopackets>`_
for generated bindings for schema versions 1 and 2. It supports the Protocol Buffers
wire format out of the box. Enable its ``serde`` feature to work with JSON. See the
`Rust binding examples <https://docs.rs/phenopackets/latest/phenopackets/>`_.

Security disclaimer
~~~~~~~~~~~~~~~~~~~
A stand-alone security review has been performed on the specification itself, however these example implementations are
offered as-is, and without any security guarantees. They will need an independent security review before they can be
considered ready for use in security-critical applications. If you integrate this code into your application it is
AT YOUR OWN RISK AND RESPONSIBILITY to arrange for an audit.
