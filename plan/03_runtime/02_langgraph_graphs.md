# LangGraph Agent Graphs

TMMR uses two inner graphs.

## MemoryExtractionGraph

```text
source spans
  -> claim extraction
  -> evidence classification
  -> mechanism claim construction
  -> validation
  -> memory write
```

## IdeaFactoryGraph

```text
problem subgraph retrieval
  -> idea hook selection
  -> idea expansion with reasoning operators
  -> idea development
  -> red-team review
  -> idea card validation
  -> idea bank write
```

## Rule

LangGraph nodes do not own persistence. They return validated objects to Temporal activities, which write through storage services.
