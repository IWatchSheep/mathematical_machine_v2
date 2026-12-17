# Independent acceptance cases — proposed extensions
- Two prepares with same input have different IDs/directories. A timeout without partial output followed by execute of same ID must never launch again.
- Change input after prepare: refuse before launch. Change artifact between prepare/execute: refuse before launch. Wrong call digest: refuse.
- Exit 2 with accepted machine-exchange.error document: retain error evidence, non-ok; exit 2 with success-schema document: reject report. Exit 1 with no output: internal-error, no trusted bytes.
- Exit 0 with matching input plus extra provenance input: invalid-output. Exit 0 with valid nonexistence: ok. Exit 0 with symlink partial or unexpected final: refuse.
- Each of 23 comparisons independently mismatched: publication refused, destination unchanged; all pass: replacement with exact verified bytes; no cross-run or cross-instance seal acceptance.
- Manifest duplicate path, case alias, directory traversal, junction, hard link, linked ancestor, FIFO: refuse without following or hashing unsafe entry. Nested ordinary folder containing listed file: accepted.
- Timeout: no fabricated exit code, no trusted output; record cleanup result. Simulated I/O failure during publication: destination unchanged before replace; report any post-replace evidence failure distinctly, not a false claim that no write occurred.
- Recompute fixture hashes independently using standard library, without runner implementation.
