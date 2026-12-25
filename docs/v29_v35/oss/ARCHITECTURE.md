# Architecture

```text
Source Registry -> Loader (SHA-256 cached) -> Validation (no eval())
                                                |
Kundali -> Fact Adapter (strict UNKNOWN) -> 8-State Evaluator -> Timing Resolver
                                                |
                     Evidence Graph + 11-Type Conflict Resolver -> Opt-in Adapter
```

Layered constraints: `classical_engine` has zero dependencies on API/UI/PDF or private book files.
