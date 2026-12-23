# PROJECT-01 executable packaging pseudocode

**Status: Assignment 23 design only.** This is not Python and not a build. A later packaging stage, if authorized, adds no mathematical branch that is not already in the accepted core, wrapper, and CLI. The accepted command-line pseudocode remains [`../cli_design/PSEUDOCODE.md`](../cli_design/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed later values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). Open decisions are [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md).

This assignment does not execute these steps.

## 1. Preconditions

```
# E-A.1; E-A.4; Assignment 23 authorization boundary
later packaging stage:
    require Author design approval of this package
    require separate Author authorization of the source checkpoint
    require separate Author authorization of tool installation and build
    require accepted CLI bytes unchanged
    require accepted wrapper, core, pins, runner, exchange, and sorter unchanged
    if any required authorization is absent:
        stop
```

## 2. Source checkpoint

```
# E-A.1; E-A.4; ED-23-4
prepare source checkpoint:
    inventory ← SOURCE_CHECKPOINT_PROPOSAL
    require published HEAD is not labeled as the source of the new CLI
    require later separately authorized commit contains the accepted bytes
    record working-tree digest and published-blob digest for each text file
        # .gitattributes stores text as LF
        # a mismatch that is not CRLF reduced to LF fails the checkpoint
    source_sha1 ← Git SHA-1 of that commit
    source_commit_field ← SHA-256 of that Git commit object
        # OD-23-2: proposed runner spelling; 40-hex SHA-1 is not legal _COMMIT
    if the later commit is absent:
        do not build
```

## 3. Separate build environment

```
# E-14; ED-23-5
prepare build environment:
    create a separate environment; do not reuse the source-test .venv as the packaging pin
    interpreter ← Windows CPython 3.15.2
    install only the hash-locked PyInstaller 6.22.3 set recorded in EXPECTED_RESULTS
    if a hash, version, or interpreter differs:
        stop
    do not disable antivirus or other protections
    re-read official release notes at that later gate
    do not pin an unreleased tree
```

## 4. Folder build

```
# E-A.2; E-G.3; E-20; ED-23-6; ED-23-7; ED-23-8
build onedir candidate:
    entry ← accepted project01_ordered_units/cli.py
        # not a second CLI
    form ← --onedir
    name ← project01
    contents directory ← default _internal
    staging ← ignored build/, never dist/
    add frozen resources: the eight pin files to destination integration_design/data
    bundle Python and the actually imported accepted packages
    do not load pins from cwd or from an external source tree
    write the candidate folder and leave the sibling manifest outside that folder
    observe frozen __file__, sys._MEIPASS, and the eight pin paths
    if PIN_DIR does not resolve to the frozen pin files:
        stop
        raise a CLI-path change for separate approval
        # this design does not edit cli.py
    if OD-23-1 later requires a comparative onefile candidate:
        build that candidate separately
        record the comparison
        do not treat the comparison as acceptance
```

## 5. Inventory and sibling manifest

```
# E-A.4; E-E.2; E-E.7; INFRA-02 §7; ED-23-9; ED-23-10
freeze candidate:
    walk the artifact folder
    refuse a link, hard link, reparse point, special file, or case collision
    list every ordinary file as path, size, sha256
    sort paths lexicographically by the relative / spelling
    write sibling manifest.json outside the artifact folder
    keys ← the ten accepted _MANIFEST_KEYS, and no others
    component ← P01
    interface_version ← 1.0.0
    artifact_version ← 1.0.0
    source_commit ← the approved 64-hex spelling from step 2
    bundled ← approved ID/version pairs
    verification_results ← freeze-time inventory statement
    encode canonical UTF-8 JSON, sorted keys, no insignificant whitespace
    if size > 1048576:
        refuse
    do not list manifest.json in files
    pin the sibling digest
    later tests do not rewrite that trusted manifest
```

## 6. Later artifact tests

```
# E-F.1; E-F.2; E-C; accepted CLI contract
test frozen artifact separately from source:
    copy the candidate folder to a directory outside the source checkout
    unset PYTHONPATH
    do not use an ambient Python for the child
    invoke project01.exe with the five-token contract
    compare the eight source-free witnesses
    check raw provenance
    run the approved CLI refusals and the positive nondivisor
    tamper or remove a frozen pin and require refusal
    check working-directory, path, and stale-name guards
    check the controlled all-ff restriction
    require that the child does not publish output.json
    verify the copied artifact against the sibling manifest
    refuse missing, modified, or extra files
    refuse a wrong version
    refuse a manifest digest mismatch
    refuse links and hard links
    record skips and non-passes separately from passes
```

## 7. Later runner, backup, and acceptance

```
# E-A.5; E-E.1; E-B; E-G.2
later gates, each separately authorized:
    Runner.execute promotions and timeouts are distinct tests
    coordinator real P01.count remains a later gate
    T01 stays the unavailability baseline until that gate
    rebuild is a new candidate
    full acceptance requires two verified copies and a restore test
    Author chooses private backup locations after the artifact exists
    do not write private paths into tracked files
    do not touch the permanent historical backups
```
