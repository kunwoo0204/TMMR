# Materials Ontology Schema

TMMR uses a compact local ontology aligned to external standards but implemented in local tables.

## Core node types

```text
MaterialSystem
Composition
Intervention
ProblemStress
Processing
Structure
Property
Mechanism
Performance
ReliabilityFailure
Evidence
HiddenVariable
Condition
SpatialLocation
TimeStage
Scale
OpenQuestion
IdeaHook
```

## Alignment policy

```text
PMDco terms align process, material, specimen, value, input, output.
PROV-O terms align source, activity, agent, derivation.
QUDT terms align quantity, unit, value.
CHAMEO terms align characterization method and measurement context.
```

The runtime does not require ontology reasoners. It stores external mappings as metadata.

## Disjointness rule

```text
Evidence node != Mechanism node
```

Example:

```text
TRPL lifetime increase = Evidence
reduced nonradiative recombination = Mechanism
"reduced recombination increased Voc" = MechanismClaim
```
