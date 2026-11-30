# Architecture

- `core/allocator.py`: allocator model, intervals, strategy selection, compaction, invariants, snapshot.
- `core/commands.py`: command grammar parser.
- `app.py`: Streamlit presentation, state, visual map, pages and optional microphone transcription.
- `tests/`: allocator correctness tests.

The simulator state is maintained in Streamlit session state. Allocation operations are validated in the allocator, rather than being trusted to UI inputs or AI output. Voice transcription is an optional API integration and the engine is usable without credentials.
