Phenopacket schema
==================

|Buf| |Java| |Python| |Rust| |JS| |Version| |Maven Central| |PyPI| |Documentation|

.. |Buf| image:: https://github.com/ga4gh/phenopacket-schema/actions/workflows/buf.yml/badge.svg?branch=master
    :target: https://github.com/ga4gh/phenopacket-schema/actions/workflows/buf.yml
    :alt: Buf lint and breaking-change checks

.. |Java| image:: https://github.com/ga4gh/phenopacket-schema/actions/workflows/maven.yml/badge.svg?branch=master
    :target: https://github.com/ga4gh/phenopacket-schema/actions/workflows/maven.yml
    :alt: Java build

.. |Python| image:: https://github.com/ga4gh/phenopacket-schema/actions/workflows/python.yml/badge.svg?branch=master
    :target: https://github.com/ga4gh/phenopacket-schema/actions/workflows/python.yml
    :alt: Python build

.. |Rust| image:: https://github.com/ga4gh/phenopacket-schema/actions/workflows/rust.yml/badge.svg?branch=master
    :target: https://github.com/ga4gh/phenopacket-schema/actions/workflows/rust.yml
    :alt: Rust build

.. |JS| image:: https://github.com/ga4gh/phenopacket-schema/actions/workflows/js.yml/badge.svg?branch=master
    :target: https://github.com/ga4gh/phenopacket-schema/actions/workflows/js.yml
    :alt: JavaScript/TypeScript build

.. |Version| image:: https://github.com/ga4gh/phenopacket-schema/actions/workflows/version.yml/badge.svg?branch=master
    :target: https://github.com/ga4gh/phenopacket-schema/actions/workflows/version.yml
    :alt: Library versions match VERSION

.. |Maven Central| image:: https://img.shields.io/maven-central/v/org.phenopackets/phenopacket-schema
    :target: https://central.sonatype.com/artifact/org.phenopackets/phenopacket-schema
    :alt: Latest Maven Central version

.. |PyPI| image:: https://img.shields.io/pypi/v/phenopackets
    :target: https://pypi.org/project/phenopackets/
    :alt: Latest PyPI version

.. |Documentation| image:: https://readthedocs.org/projects/phenopacket-schema/badge/?version=v2
    :target: https://phenopacket-schema.readthedocs.io/en/v2/?badge=v2
    :alt: Documentation Status

This has been produced as part of the `GA4GH`_ `Clinical Phenotype Data Capture Workstream`_ and it merges the existing
`GA4GH metadata-schemas`_ work with a more focused model from the `phenopacket-reference-implementation`_.

.. _GA4GH: https://ga4gh.org
.. _Clinical Phenotype Data Capture Workstream: https://ga4gh-cp.github.io/
.. _GA4GH metadata-schemas: https://github.com/ga4gh-metadata/metadata-schemas
.. _phenopacket-reference-implementation: https://github.com/phenopackets/phenopacket-reference-implementation


This is a re-defined version of the original phenopacket with a more individual-centric approach. This new approach was
taken in order to simplify the code required to represent and manipulate the data and also better represent this sort
of data as it is in day to day use.

Documentation
=============

The core documentation can be found at `Documentation`_. This README covers the repository as a whole: its layout,
versioning and releases, and working on the schema. Each library has its own README (see `Libraries`_).

.. _Documentation: https://phenopacket-schema.readthedocs.io/en/latest

Scope and Purpose
=================
The goal of the phenopacket-schema is to define the phenotypic description of a patient/sample in the context of rare
disease or cancer genomic diagnosis. It aims to provide sufficient and shareable information of the data outside of the
EHR (Electronic Health Record) with the aim of enabling capturing of sufficient structured data at the point of care by
a clinician or clinical geneticist for sharing with other labs or computational analysis of the data in clinical or
research environments.

The schema aims to define a common, limited set of data types which may be composed into more specialised types for data
sharing between resources using an agreed upon common schema (as defined in base.proto).

This common schema has been used to define the 'Phenopacket' which is a catch-all collection of data types, specifically
focused on representing rare-disease or cancer samples for both initial data capture and analysis. The phenopacket is
designed to be both human and machine-readable, and to inter-operate with the HL7 Fast Healthcare Interoperability
Resources Specification (aka FHIR®).

Versioning
==========

The schema and the libraries use `semantic versioning`_. All the libraries are released together, from one git tag,
with the version in the ``VERSION`` file at the root of the repository.

The schema version is the ``Major.Minor`` part of ``VERSION``: ``2.0`` for every 2.0.x release. It is the version that
phenopackets record in ``MetaData.phenopacket_schema_version`` (``proto/phenopackets/schema/v2/core/meta_data.proto``).
It has no patch part because every change that senders and receivers of phenopackets can see is at least a minor
release. A patch release can't change anything they can see (see below).

The ``.proto`` files in ``proto/`` are the source of truth, including their comments, which are the normative
description of each field; the documentation is written from them.

- **Patch** releases (``2.0.3``) don't change what a valid phenopacket is, so they keep the schema version: the
  schema, without its comments, is identical to the previous release's. They can fix proto comments that clarify
  without changing the meaning, fix the libraries (packaging, a library bug) and update the code generators or
  protobuf runtimes the libraries use. A comment change that changes the meaning (a *should* becoming a *must*,
  narrowing a field's allowed values), a new ``deprecated`` option and a changed file option are not patch changes.
- **Minor** releases (``2.1.0``) only add to the schema: new messages, new fields with new field numbers, new enum
  values. Libraries can read files from older minor versions, and from newer ones if they ignore unknown fields.
- **Major** releases (``3.0.0``) add a new schema package (``org.phenopackets.schema.v3``) alongside the old one.
  Existing fields are never renumbered, retyped or renamed, because field names are part of the JSON format.
  ``buf breaking`` enforces this on every pull request (see `Working on the schema with Buf`_).

Changes to ``docs/`` and ``examples/`` need no release.

``python3 scripts/version.py check-bump`` checks the first rule. It compares the schema with the one in the last
release tag, both built with ``buf build --exclude-source-info`` so that comments are left out, and fails if anything
has changed but ``VERSION`` is only a patch release after it. Until ``VERSION`` is bumped, it reports what the next
release has to be. Whether a comment change alters the meaning is still for the reviewers to decide. The check
compares with release tags made in the current repository layout (``vX.Y.Z``, with the schema in ``proto/``), so it
starts working from the first release after 2.0.2: earlier releases are skipped.

.. _semantic versioning: https://semver.org

Releasing
---------
``VERSION`` holds ``X.Y.Z``, or ``X.Y.Z-alpha.N`` / ``-beta.N`` / ``-rc.N`` for a pre-release. The
``scripts/version.py`` script (Python 3.11+) copies it into every library's manifest and lockfile, so don't edit the
version in those files by hand:

====================================================  ===============================================
``java/pom.xml``                                      ``2.1.0-rc.1``
``python/pyproject.toml``, ``python/uv.lock``         ``2.1.0rc1`` (the `PEP 440`_ spelling)
``rust/Cargo.toml``, ``rust/Cargo.lock``              ``2.1.0-rc.1``
``js/package.json``, ``js/package-lock.json``         ``2.1.0-rc.1``
``docs/conf.py``                                      reads ``VERSION`` itself
====================================================  ===============================================

To make a release:

.. code:: bash

    $ python3 scripts/version.py check-bump  # says whether the next release must be a minor one
    $ python3 scripts/version.py set 2.1.0   # updates VERSION, the manifests and (with uv, cargo and npm) the lockfiles
    $ python3 scripts/version.py check-bump  # fails if 2.1.0 isn't a big enough step for the schema changes
    $ git commit -am "Release 2.1.0"
    $ git tag v2.1.0
    $ git push origin master v2.1.0

Then publish each library by hand, from the tagged commit, as described in the Releasing section of its README (see
`Libraries`_). The Java,
Python, Rust and JS workflows each contain a ``publish`` job that does this on a release tag, but they are commented out
until the owners of every package have agreed to publishing from CI and set it up.

The ``Version`` GitHub workflow runs ``python3 scripts/version.py check`` on every push and pull request. It fails if
any manifest or lockfile disagrees with ``VERSION``, and, for a tag, if the tag isn't ``v`` followed by ``VERSION``. The
``publish`` jobs run the same check before they publish anything. The workflow also runs ``check-bump`` (which needs
git and the Buf CLI, or uv to fetch it). ``python3 scripts/version.py set`` with no
version re-applies ``VERSION`` to every file.

.. _PEP 440: https://peps.python.org/pep-0440/

Email list
==========
There is a low-volume mailing list for announcements about phenopackets at phenopackets@groups.io. More information
about this list is available at https://groups.io/g/phenopackets.

Usage
=====
The Phenopacket schema is defined using `Protobuf`_ which is `"a language-neutral, platform-neutral extensible mechanism
for serializing structured data"`.  There are two ways to use this library, firstly using the ``Phenopacket`` as an
exchange mechanism, secondly as a schema of basic types on which to build more specialist messages, yet allow for easy
interoperability with other resources using the phenopackets schema. The following sections describe how to achieve
these two things.

.. _Protobuf: https://protobuf.dev

Exchanging Phenopackets directly
--------------------------------
There are no explicit relationships defined between fields in the phenopacket (apart from the Pedigree), so it is vital
that resources exchanging phenopackets agree on what is valid and what the fields mean in relation to other fields in
the phenopacket. For example the ``Phenopacket.genes`` field may be agreed upon as representing the genes for a gene
panel in one context, or a set of candidate genes or perhaps a diagnosed causative gene.

Phenopackets are usually exchanged as JSON. Every library below reads and writes the canonical `protobuf JSON
mapping`_ (``lowerCamelCase`` field names, enum values as strings, timestamps as RFC 3339 strings), so a phenopacket
written by one can be read by all the others.

The example phenopackets in ``examples/`` keep the libraries in line with each other. They are written in the canonical
JSON form, and every library's tests read each ``*.json`` file there (a new example is picked up automatically) and
check that:

- it parses strictly, so every field in it is in the schema;
- it survives a JSON round trip and a binary round trip unchanged;
- printing it gives back the same JSON document. As every library must reproduce the same files, they all write the
  same JSON. The one accepted difference is that the Rust crate writes UTC timestamps as ``+00:00`` rather than ``Z``.

.. _protobuf JSON mapping: https://protobuf.dev/programming-guides/json/

Building new messages from the schema
-------------------------------------
There is an example of how to do this included in the `mme.proto`_ file. Here the Matchmaker Exchange (MME) API has been
implemented using the phenopackets schema, defining custom messages as required, but re-using messages from
`base.proto`_ where applicable. Using the above example, perhaps the ``Phenopacket.genes`` is a problem as you wish to
record not only the gene panels ordered, but also the candidate genes discovered in two separate fields. In this case,
a new bespoke message could be created, using the ``Gene`` as a building block.

To compile your own messages, add ``proto/`` to the protobuf compiler's import path, or use a library that ships the
``.proto`` files (the Java jar does; see `java/README.md`_).

.. _mme.proto: https://github.com/ga4gh/phenopacket-schema/blob/master/java/src/test/proto/mme.proto
.. _base.proto: https://github.com/ga4gh/phenopacket-schema/blob/master/proto/phenopackets/schema/v1/base.proto

Repository layout
=================
The ``.proto`` files in ``proto/`` are the single source of truth. Each library generates its code from them as part of
its own build, using that language's usual tools, so none of the generated code is checked in.

====================  ======================================================================================
``proto/``            The schema: ``phenopackets/schema/v1``, ``phenopackets/schema/v2`` and the vendored
                      GA4GH VRS/VRSATILE ``ga4gh/vrs/v1`` and ``ga4gh/vrsatile/v1``
``examples/``         Example phenopackets, by schema version, used by the tests of every library
``java/``             Java library (Maven), published to Maven Central
``python/``           Python library (uv/hatch), published to PyPI
``rust/``             Rust crate (Cargo)
``js/``               JavaScript/TypeScript library (npm)
``docs/``             The `Documentation`_ (Sphinx, published on Read the Docs)
``buf.yaml``          Buf lint and breaking-change rules for ``proto/``
``buf.gen.yaml``      ``buf generate`` config for the C++ and JSON Schema outputs
====================  ======================================================================================

Libraries
=========
Each library is generated from ``proto/`` by its own build, with that language's usual protobuf tools, and has its
own README covering installation, usage, building from source and releasing.

=========================  =======================================  ==========================  ======================
Language                   Package                                  Published to                README
=========================  =======================================  ==========================  ======================
Java 11+                   ``org.phenopackets:phenopacket-schema``  Maven Central               `java/README.md`_
Python 3.10+               ``phenopackets``                         PyPI                        `python/README.md`_
Rust 1.82+                 ``phenopacket-schema``                   not yet (use it from git)   `rust/README.md`_
JavaScript / TypeScript    ``phenopackets``                         not yet                     `js/README.md`_
=========================  =======================================  ==========================  ======================

All of them read and write the same JSON, and their tests share the examples in ``examples/`` (see
`Exchanging Phenopackets directly`_).

.. _java/README.md: java/README.md
.. _python/README.md: python/README.md
.. _rust/README.md: rust/README.md
.. _js/README.md: js/README.md

Other languages
---------------
``buf generate`` (see below) writes C++ code to ``gen/cpp/``. Other languages need to compile the files in ``proto/``
themselves. The protobuf site lists the `supported languages`_ and how to generate code for each.

.. _supported languages: https://protobuf.dev/reference/

Working on the schema with Buf
==============================
`Buf`_ lints the ``.proto`` files, checks changes for backwards compatibility, and generates the C++ and `JSON Schema`_
outputs. After `installing Buf`_, run these from the repository root:

.. code:: bash

    $ buf lint                                     # style checks (configured in buf.yaml)
    $ buf breaking --against '.git#branch=master'  # check for wire, JSON or API incompatible changes
    $ buf generate                                 # writes generated code to gen/ (configured in buf.gen.yaml)

``buf generate`` produces:

=====================  ====================================================================================
``gen/cpp/``           ``*.pb.h`` / ``*.pb.cc``
``gen/jsonschema/``    JSON Schema (draft 2020-12) for every message, using the JSON field names that
                       phenopacket files use. The ``*.jsonschema.bundle.json`` files are self-contained,
                       e.g. ``org.phenopackets.schema.v2.Phenopacket.jsonschema.bundle.json`` can be used
                       on its own to validate a v2 phenopacket.
=====================  ====================================================================================

The ``gen/`` directory is not checked in. CI builds it on every push and pull request and uploads it as the
``buf-gen`` workflow artifact. CI also runs ``buf breaking`` on every pull request, so an accidental incompatible
change to the schema fails the build.

.. _Buf: https://buf.build
.. _installing Buf: https://buf.build/docs/cli/installation/
.. _JSON Schema: https://json-schema.org

VRS protobuf
------------
``proto/ga4gh/vrs/v1/vrs.proto`` is a vendored copy of ``schema/vrs.proto`` from the `VRS protobuf`_ repository. VRS v1 is
frozen, so the file is checked in directly rather than tracked as a git submodule.

.. _VRS protobuf: https://github.com/ga4gh/vrs-protobuf
