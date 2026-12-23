# PROJECT-01 executable packaging pseudocode

**Status: Assignment 24 amended packaging design.** This is not Python and not a build. A later packaging stage, if authorized, adds no mathematical branch that is not already in the accepted core, wrapper, and CLI. The accepted command-line pseudocode remains [`../cli_design/PSEUDOCODE.md`](../cli_design/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed later values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). The five decisions are closed in [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md). The original Assignment 23 pseudocode is preserved in [`previous/assignment-23/PSEUDOCODE.md`](previous/assignment-23/PSEUDOCODE.md).

This assignment does not execute these steps.

## 1. Preconditions

```
# E-A.1; E-A.4; Assignment 24 authorization boundary
later packaging stage:
    require Author design approval of this package
        # granted 2026-12-23 with OD-23-1 through OD-23-5 and ED-23R-1 through ED-23R-4
    require separate Author authorization of the source checkpoint
    require a verified committed checkpoint after that authorization
    require separate Author authorization of tool installation and build
    require accepted CLI bytes unchanged
    require accepted wrapper, core, pins, runner, exchange, and sorter unchanged
    if any required authorization is absent:
        stop
```

## 2. Source checkpoint

```
# E-A.1; E-A.4; ED-23-4; OD-23-2; ED-23R-3
prepare source checkpoint:
    inventory ← SOURCE_CHECKPOINT_PROPOSAL
    require published HEAD is not labeled as the source of the new CLI
    require later separately authorized commit contains the accepted bytes
    require recipe BUILD_RECIPE.md and lock packaging-lock.txt in that inventory
    record working-tree digest and published-blob digest for each text file
        # .gitattributes stores text as LF
        # a mismatch that is not CRLF reduced to LF fails the checkpoint
    require canonical pin and witness digests unchanged
    source_sha1 ← Git SHA-1 of that commit
    recover uncompressed native commit object bytes without re-encoding
        # ASCII "commit " + decimal payload length + NUL + raw payload
    require SHA-1 of those bytes equals source_sha1
    source_commit_field ← SHA-256 of those same uncompressed bytes
        # OD-23-2: 64 lowercase hex; 40-hex SHA-1 is not legal _COMMIT
        # payload-only SHA-256 is a different value and is not the field
    record source_sha1, source_commit_field, tree, and accepted source identities
    if the later commit is absent:
        do not build
```

## 3. Separate build environment

```
# E-14; ED-23-5; ED-23R-1
prepare build environment:
    create a separate environment; do not reuse the source-test .venv as the packaging pin
    interpreter ← Windows x64 standard CPython 3.15.2, non-freethreaded
    require Py_GIL_DISABLED 0 and 64-bit AMD64
    install only with --only-binary=:all: --require-hashes -r packaging-lock.txt
    require the seven-wheel Windows closure recorded in the lock
    if a hash, version, interpreter, or transitive dependency differs:
        stop
        # no unpinned source-build fallback
    do not disable antivirus or other protections
    re-read official release notes at that later gate
    recheck every lock hash and transitive dependency
    do not pin an unreleased tree
```

## 4. Folder build

```
# E-A.2; E-G.3; E-20; ED-23-6; ED-23-7; ED-23-8; OD-23-1; OD-23-4; ED-23R-1
build onedir candidate:
    require clean committed source snapshot
    entry ← accepted project01_ordered_units/cli.py
        # not a second CLI
    form ← --onedir
    name ← project01
    contents directory ← default _internal
    staging ← unique unused ignored build/ root
    require the staging root does not already exist
    do not pass --noconfirm
    do not write dist/
    add exactly eight --add-data file entries
        # each quoted SOURCE:integration_design/data
        # four p01.nX.rules.json and four .architecture.json
        # no directory inclusion of other JSON, CSV, or witness files
    bundle Python and the actually imported accepted packages
    do not load pins from cwd or from an external source tree
    write the candidate folder project01 and leave the sibling manifest outside that folder
    rename project01 to project01_v1.0.0 only through the planned new layout
    require executable remains project01.exe
    observe frozen __file__, sys._MEIPASS, and the eight pin paths
        # with source checkout unavailable, PYTHONPATH unset, no ambient Python
    if PIN_DIR does not resolve to _internal/integration_design/data:
        stop
        raise a CLI-path change for separate approval
        # this design does not edit cli.py
    do not build a comparative onefile candidate
        # OD-23-1 waived that new V2 trial
```

## 5. Inventory and sibling manifest

```
# E-A.4; E-E.2; E-E.7; INFRA-02 §7; ED-23-9; OD-23-3; OD-23-5
freeze candidate:
    walk the artifact folder
    refuse a link, hard link, reparse point, special file, or case collision
    list every ordinary file as path, size, sha256
    sort paths lexicographically by the relative / spelling
    write sibling candidate manifest.json outside the artifact folder
    keys ← the ten accepted _MANIFEST_KEYS, and no others
    component ← P01
    interface_version ← 1.0.0
    artifact_version ← 1.0.0
    source_commit ← the approved 64-hex spelling from step 2
    bundled ← machine_exchange 1.0.0, machine_runner 1.0.0, machine_sorter 1.0.0
    verification_results ← candidate inventory statement
    encode canonical UTF-8 JSON, sorted keys, no insignificant whitespace
    if size > 1048576:
        refuse
    do not list manifest.json in files
    pin the candidate sibling digest
    native direct and runner tests use that candidate digest
```

## 6. Later artifact tests

```
# E-F.1; E-F.2; E-C; accepted CLI contract; ED-23R-2; ED-23R-4
test frozen artifact separately from source:
    copy the candidate folder to a directory outside the source checkout
    unset PYTHONPATH
    do not use an ambient Python for the child
    invoke project01.exe with the five-token contract
    compare the eight source-free witnesses
    check raw provenance
    run the approved CLI refusals and the positive nondivisor
        # exit 2 requires canonical error partial and problems.csv
        # missing or tampered frozen pin under direct child invocation is exit 1, wrap 0
        # host runner artifact refusal of altered listed pin bytes is a distinct finding
    check working-directory, path, and stale-name guards
    check the controlled all-ff restriction
    require that the child does not publish output.json
    verify the copied artifact against the sibling manifest
    refuse missing, modified, or extra files
    refuse a wrong version
    refuse a manifest digest mismatch
    refuse links and hard links
    tests that alter candidates use disposable copies
    record skips and non-passes separately from passes
```

## 7. Later runner, final manifest, backup, and acceptance

```
# E-A.5; E-E.1; E-B; E-G.2; OD-23-5; ED-23R-4
later gates, each separately authorized:
    Runner.execute promotions and timeouts are distinct tests
    require actual Windows runner verification, promotion, and timeout cleanup
    finalize verification_results with actual completed outcomes and references
    record candidate digest and final digest; preserve both
    verify the unchanged complete folder under the final digest
    rerun manifest-dependent positive runner checks with fresh call and ledger records
    do not reuse earlier seals
    if final qualification fails:
        reject the candidate
        do not rewrite a trusted manifest
    coordinator real P01.count remains a later gate
    T01 stays the unavailability baseline until that gate
    rebuild is a new candidate
    full acceptance requires two verified copies and a restore test
    Author chooses private backup locations after the artifact exists
    do not write private paths into tracked files
    do not touch the permanent historical backups
    place at a new unused dist/ path only after separate authorization
```
