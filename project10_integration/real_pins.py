"""Coordinator-held pins of the real P01.count binding. ED-37B-3. CONTAINER.md.

These are constants of the binding. They are never read from the caller's
configuration, because a digest supplied beside its own bytes proves nothing.
Changing one is a reviewed change of the binding.

The extension to n = 1, 4, and 12 follows p01_count_extension_design. ED-48-2.
P01.describe for two n = 4 witnesses follows p01_describe_design. ED-61-2, ED-61-3.
The other three operations follow p01_operations_design. ED-67-1 to ED-67-3.
"""

from collections import namedtuple

COMPONENT = "P01"
COMMAND = "count"
STAGE_ID = "P01.count"
FIXTURE_ID = "real"
REAL_KEY = (COMPONENT, COMMAND, "real")

# The authorized work root is a directory of this name. ED-37-6, ED-38A-1.
WORK_ROOT_NAME = "dist"
# Installed artifact, relative to the work root.
VERSION_ROOT = "/project01/v1.0.0"
ARTIFACT_FOLDER = "project01_v1.0.0"
EXECUTABLE = "project01.exe"
MANIFEST = "manifest.json"
MANIFEST_SHA256 = "d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14"
MANIFEST_SIZE = 7802
FOLDER_SHA256 = "6be4e7c3dd10a5d62a0a1c92c4208d79a0a9bdae301487a1f2c1b43b2f83ac82"
EXECUTABLE_SHA256 = "97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee"
EXECUTABLE_SIZE = 2451416
ARTIFACT_FILES = 25
DIRECTORIES = frozenset({
    "project01_v1.0.0",
    "project01_v1.0.0/_internal",
    "project01_v1.0.0/_internal/integration_design",
    "project01_v1.0.0/_internal/integration_design/data",
})
ARTIFACT_VERSION = "1.0.0"
COMPONENT_INTERFACE_VERSION = "1.0.0"
SCHEMA = "project01.io"
SCHEMA_VERSION = "1.0.0"

# p01.n6 container.
RULESET_ID = "p01.n6"
RULES_SHA256 = "6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee"
ARCHITECTURE_SHA256 = "8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb"
REQUEST_BUNDLE = "CountRequest"
RESULT_BUNDLE = "CountResult"

# Accepted coordinator documents.
COORDINATOR_RULES_SHA256 = "097581baef26b9c2f3bf2ecaf6a2116f4ee60bda77c56652ca56f1997676f0ee"
COORDINATOR_ARCHITECTURE_SHA256 = "5bec183fee5864f41f6fc808ed8e8ccb26090647687e736db2964bcf802cfc79"
INVENTORY_SHA256 = "ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133"

# Bound request identities. ED-37-8.
PLAN_SCOPES = {
    "db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2": "R02",
    "72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed": "R03",
}

# Independently fixed n = 6 witnesses. Nothing here is computed by PROJECT-10.
N = 6
PARTITIONS = 32
EQUAL_PARTITIONS = 4
REQUEST_SHA256 = "a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216"
REQUEST_SIZE = 143
RESULT_SHA256 = "36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590"
RESULT_SIZE = 417
INPUT_NAME = "input.json"

# MAX_PATH 200 less the longest generated suffixes, 91 and 94. ED-37-6.
SECTION_ROOT_LIMIT = 109
WORK_ROOT_LIMIT = 106

# One immutable record for each approved count. ED-48-2, ED-48A-3. The counts were
# derived outside PROJECT-10. The coordinator only compares them.
CountCase = namedtuple("CountCase", (
    "name", "n", "ruleset_id", "rules_sha256", "architecture_sha256",
    "request_sha256", "request_size", "partitions", "equal_partitions",
    "result_sha256", "result_size", "rule_key", "architecture_key",
    "section_root_limit", "folder",
))
CASE_NAMES = ("n1", "n4", "n6", "n12")
# The name p01.n12 is one character longer, so its section root limit is 108. ED-48-6.
_NEW_CASES = {
    "n1": CountCase(
        name="n1", n=1, ruleset_id="p01.n1",
        rules_sha256="4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5",
        architecture_sha256="6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0",
        request_sha256="d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c", request_size=143,
        partitions=1, equal_partitions=1,
        result_sha256="79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460", result_size=416,
        rule_key="p01_n1_rule_bytes", architecture_key="p01_n1_architecture_bytes",
        section_root_limit=109, folder="p01-n1",
    ),
    "n4": CountCase(
        name="n4", n=4, ruleset_id="p01.n4",
        rules_sha256="2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        architecture_sha256="178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
        request_sha256="717f0e07531c9c4d6e7046a5c9791dc76c37930be3140a1129760ec6cee994fb", request_size=143,
        partitions=8, equal_partitions=3,
        result_sha256="5a20633d39c4642ab89ab667d2a1a81e8aca4663ecc1a314c45bd22ad8675bd7", result_size=416,
        rule_key="p01_n4_rule_bytes", architecture_key="p01_n4_architecture_bytes",
        section_root_limit=109, folder="p01-n4",
    ),
    "n12": CountCase(
        name="n12", n=12, ruleset_id="p01.n12",
        rules_sha256="1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385",
        architecture_sha256="ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226",
        request_sha256="05e1efd85a2e3ec53b90bad3e4d5400cd63052a49f0242d2c05c6b05d90c2f02", request_size=144,
        partitions=2048, equal_partitions=6,
        result_sha256="4daccd3e5f12070ac56b18fd72be74cd64e416b8640e5973a87f52f938688d5a", result_size=420,
        rule_key="p01_n12_rule_bytes", architecture_key="p01_n12_architecture_bytes",
        section_root_limit=108, folder="p01-n12",
    ),
}


def approved_case(name):
    """The approved record of that name, or None."""

    if type(name) is not str or name not in CASE_NAMES:
        return None
    if name != "n6":
        return _NEW_CASES[name]
    # Built on request from the accepted constants, not once at import. ED-48-2.
    return CountCase(
        name="n6", n=N, ruleset_id=RULESET_ID,
        rules_sha256=RULES_SHA256, architecture_sha256=ARCHITECTURE_SHA256,
        request_sha256=REQUEST_SHA256, request_size=REQUEST_SIZE,
        partitions=PARTITIONS, equal_partitions=EQUAL_PARTITIONS,
        result_sha256=RESULT_SHA256, result_size=RESULT_SIZE,
        rule_key="p01_n6_rule_bytes", architecture_key="p01_n6_architecture_bytes",
        section_root_limit=SECTION_ROOT_LIMIT, folder="p01-n6",
    )


# What differs between the two operations. ED-61-2.
Operation = namedtuple("Operation", (
    "command", "stage_id", "request_bundle", "result_bundle", "decision",
    "plan_scopes", "evidence_key", "reason_pin", "reason_case", "reason_rejected",
))

# One immutable record for each approved describe. ED-61-3, ED-61-4. The tables were
# derived outside PROJECT-10. The coordinator only compares them. A table is a tuple
# of rows, and a row is a tuple of (column, value) pairs.
DescribeCase = namedtuple("DescribeCase", (
    "name", "ruleset_id", "rules_sha256", "architecture_sha256",
    "request_sha256", "request_size", "result_sha256", "result_size",
    "rule_key", "architecture_key", "section_root_limit", "folder",
    "request_field", "request_rows", "chains", "blocks", "properties",
))
DESCRIBE_CASE_NAMES = ("n4_cut2", "comp_31")
# The approved machine requests that plan P01.describe. ED-61-8.
DESCRIBE_PLAN_SCOPES = {
    "844c53e4af9ad526fc812d93768a7930bdd819c54d2a74a5fb77d6b65e5cba8c": "D02",
    "291c618ec8713d2bb2cfe1392cc7bb655f1cf919e8f6c051ed020dd09ac16d72": "D03",
}
_DESCRIBE_CASES = {
    "n4_cut2": DescribeCase(
        name="n4_cut2", ruleset_id="p01.n4",
        rules_sha256="2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        architecture_sha256="178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
        request_sha256="ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5", request_size=204,
        result_sha256="ec14ee9bcf3081030839c23a3c079387a4822a08c94f250a35f8af5ca879089b", result_size=700,
        rule_key="p01_n4_rule_bytes", architecture_key="p01_n4_architecture_bytes",
        # DescribeRequest is three characters longer than CountRequest. ED-61-11.
        section_root_limit=106, folder="p01-describe-n4-cut2",
        request_field="chains",
        request_rows=((("chain_id", "c.4.2"), ("cuts", (2,)), ("n", 4)),),
        chains=((("chain_id", "c.4.2"), ("cuts", (2,)), ("n", 4)),),
        blocks=(
            (("block_index", 0), ("chain_id", "c.4.2"), ("length", 2), ("start", 0)),
            (("block_index", 1), ("chain_id", "c.4.2"), ("length", 2), ("start", 2)),
        ),
        properties=((
            ("block_count", 2), ("block_length", 2), ("chain_id", "c.4.2"),
            ("composition", (2, 2)), ("is_equal", True),
        ),),
    ),
    # An unequal partition is a correct answer. It has no block_length. E61.8.
    "comp_31": DescribeCase(
        name="comp_31", ruleset_id="p01.n4",
        rules_sha256="2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        architecture_sha256="178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
        request_sha256="6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840", request_size=214,
        result_sha256="a8a63a23a9194dbf0f9f6661c7032a7add055293975edfd68a816e8c33f35ac4", result_size=688,
        rule_key="p01_n4_rule_bytes", architecture_key="p01_n4_architecture_bytes",
        section_root_limit=106, folder="p01-describe-comp-31",
        request_field="compositions",
        request_rows=((("chain_id", "c.4.31"), ("parts", (3, 1))),),
        chains=((("chain_id", "c.4.31"), ("cuts", (3,)), ("n", 4)),),
        blocks=(
            (("block_index", 0), ("chain_id", "c.4.31"), ("length", 3), ("start", 0)),
            (("block_index", 1), ("chain_id", "c.4.31"), ("length", 1), ("start", 3)),
        ),
        properties=((
            ("block_count", 2), ("chain_id", "c.4.31"),
            ("composition", (3, 1)), ("is_equal", False),
        ),),
    ),
}


# One immutable record for each approved case of the three other operations. ED-67-1.
# The tables were derived outside PROJECT-10 and are only compared. ``request`` and
# ``result`` are tuples of (field, value). A table is a tuple of rows, and a row is a
# tuple of (column, value) pairs. An empty table is a statement, not a gap.
TableCase = namedtuple("TableCase", (
    "name", "command", "ruleset_id", "rules_sha256", "architecture_sha256",
    "request_sha256", "request_size", "result_sha256", "result_size",
    "rule_key", "architecture_key", "section_root_limit", "folder",
    "request", "result",
))
TABLE_CASE_NAMES = ("equal_n6", "equal_n4_d3", "refine_n4", "joinmeet_n12")
_TABLE_CASES = {
    "equal_n6": TableCase(
        name="equal_n6", command="equal-partitions", ruleset_id="p01.n6",
        rules_sha256="6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee",
        architecture_sha256="8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb",
        request_sha256="cd15fcb4a17d06ca44a44a722cb5769514b060e880a5bd868d2752c17267a96c", request_size=153,
        result_sha256="5322c239c3269cb0cbdee7b3ce043fc13dbbd60b5525fd62fa01242572a450a7", result_size=1992,
        rule_key="p01_n6_rule_bytes", architecture_key="p01_n6_architecture_bytes",
        section_root_limit=99, folder="p01-equal-n6",
        request=(
            ("n", 6),
        ),
        result=(
            ("chains", (
                (("chain_id", "eq.6.1"), ("cuts", (1, 2, 3, 4, 5)), ("n", 6)),
                (("chain_id", "eq.6.2"), ("cuts", (2, 4)), ("n", 6)),
                (("chain_id", "eq.6.3"), ("cuts", (3,)), ("n", 6)),
                (("chain_id", "eq.6.6"), ("cuts", ()), ("n", 6)),
            )),
            ("blocks", (
                (("block_index", 0), ("chain_id", "eq.6.1"), ("length", 1), ("start", 0)),
                (("block_index", 1), ("chain_id", "eq.6.1"), ("length", 1), ("start", 1)),
                (("block_index", 2), ("chain_id", "eq.6.1"), ("length", 1), ("start", 2)),
                (("block_index", 3), ("chain_id", "eq.6.1"), ("length", 1), ("start", 3)),
                (("block_index", 4), ("chain_id", "eq.6.1"), ("length", 1), ("start", 4)),
                (("block_index", 5), ("chain_id", "eq.6.1"), ("length", 1), ("start", 5)),
                (("block_index", 0), ("chain_id", "eq.6.2"), ("length", 2), ("start", 0)),
                (("block_index", 1), ("chain_id", "eq.6.2"), ("length", 2), ("start", 2)),
                (("block_index", 2), ("chain_id", "eq.6.2"), ("length", 2), ("start", 4)),
                (("block_index", 0), ("chain_id", "eq.6.3"), ("length", 3), ("start", 0)),
                (("block_index", 1), ("chain_id", "eq.6.3"), ("length", 3), ("start", 3)),
                (("block_index", 0), ("chain_id", "eq.6.6"), ("length", 6), ("start", 0)),
            )),
            ("properties", (
                (("block_count", 6), ("block_length", 1), ("chain_id", "eq.6.1"), ("composition", (1, 1, 1, 1, 1, 1)), ("is_equal", True)),
                (("block_count", 3), ("block_length", 2), ("chain_id", "eq.6.2"), ("composition", (2, 2, 2)), ("is_equal", True)),
                (("block_count", 2), ("block_length", 3), ("chain_id", "eq.6.3"), ("composition", (3, 3)), ("is_equal", True)),
                (("block_count", 1), ("block_length", 6), ("chain_id", "eq.6.6"), ("composition", (6,)), ("is_equal", True)),
            )),
            ("absences", ()),
        ),
    ),
    "equal_n4_d3": TableCase(
        name="equal_n4_d3", command="equal-partitions", ruleset_id="p01.n4",
        rules_sha256="2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        architecture_sha256="178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
        request_sha256="b5fc6554fa675eadd59f6f4557631e96db1c2dfa889189fb198b55fbd8fed00f", request_size=159,
        result_sha256="4bdd3430068bc2433be2103be9ae75d89347ade154f1e771f041e9554fcd6417", result_size=506,
        rule_key="p01_n4_rule_bytes", architecture_key="p01_n4_architecture_bytes",
        section_root_limit=99, folder="p01-equal-n4-d3",
        request=(
            ("d", 3),
            ("n", 4),
        ),
        result=(
            ("chains", ()),
            ("blocks", ()),
            ("properties", ()),
            ("absences", (
                (("d", 3), ("n", 4), ("reason", "d does not divide n"), ("status", "no-equal-partition")),
            )),
        ),
    ),
    "refine_n4": TableCase(
        name="refine_n4", command="refine", ruleset_id="p01.n4",
        rules_sha256="2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        architecture_sha256="178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
        request_sha256="8b6ee48159dd1aa100d10e5b2f7934730a50136ebffb8a78891e2876b102ff37", request_size=355,
        result_sha256="7ea6b17b18430032e7e4575f1e76d05c242b3079545eabbf272eef7a4b76ce77", result_size=439,
        rule_key="p01_n4_rule_bytes", architecture_key="p01_n4_architecture_bytes",
        section_root_limit=108, folder="p01-refine-n4",
        request=(
            ("chains", (
                (("chain_id", "a.fine"), ("cuts", (1, 2, 3)), ("n", 4)),
                (("chain_id", "b.coarse"), ("cuts", (2,)), ("n", 4)),
            )),
            ("pairs", (
                (("a_chain_id", "a.fine"), ("b_chain_id", "b.coarse"), ("pair_id", "p1")),
            )),
        ),
        result=(
            ("refinements", (
                (("a_refines_b", True), ("b_refines_a", False), ("pair_id", "p1")),
            )),
        ),
    ),
    "joinmeet_n12": TableCase(
        name="joinmeet_n12", command="join-meet", ruleset_id="p01.n12",
        rules_sha256="1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385",
        architecture_sha256="ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226",
        request_sha256="a6201859ae7aaac47ae706d94c011c4f2c9a03994546864181596a53ea9c6ec7", request_size=342,
        result_sha256="ef8284ecd0ced9f599a9e0f7ae7397ca34f810c3751ed8611848bb9bbcf73e9e", result_size=680,
        rule_key="p01_n12_rule_bytes", architecture_key="p01_n12_architecture_bytes",
        section_root_limit=105, folder="p01-joinmeet-n12",
        request=(
            ("chains", (
                (("chain_id", "k3"), ("cuts", (3, 6, 9)), ("n", 12)),
                (("chain_id", "k4"), ("cuts", (4, 8)), ("n", 12)),
            )),
            ("pairs", (
                (("a_chain_id", "k4"), ("b_chain_id", "k3"), ("pair_id", "p12")),
            )),
        ),
        result=(
            ("chains", (
                (("chain_id", "join.p12"), ("cuts", (3, 4, 6, 8, 9)), ("n", 12)),
                (("chain_id", "k3"), ("cuts", (3, 6, 9)), ("n", 12)),
                (("chain_id", "k4"), ("cuts", (4, 8)), ("n", 12)),
                (("chain_id", "meet.p12"), ("cuts", ()), ("n", 12)),
            )),
            ("joinmeet", (
                (("join_id", "join.p12"), ("meet_id", "meet.p12"), ("pair_id", "p12")),
            )),
        ),
    ),
}
_TABLE_OPERATIONS = {
    "equal-partitions": Operation(
        command="equal-partitions", stage_id="P01.equal-partitions",
        request_bundle="EqualPartitionsRequest", result_bundle="EqualPartitionsResult",
        decision="bound-equal-partitions",
        plan_scopes={
            "871d9ca8fa2f653b22b86ebece0e6e46395b7ee2105cf40034a99009158c9446": "E02",
            "c42d7de43bc1002edb2ec6eb252bddbf7152e9418b528778dd0f6c9f505a6965": "E03",
        },
        evidence_key="equal_partitions_request_sha256",
        reason_pin="equal-partitions request pin mismatch",
        reason_case="equal-partitions case not approved",
        reason_rejected="equal-partitions request rejected",
    ),
    "refine": Operation(
        command="refine", stage_id="P01.refine",
        request_bundle="RefineRequest", result_bundle="RefineResult",
        decision="bound-refine",
        plan_scopes={
            "ff60001e9da5844ae657b6d71fe663292b4d12d1770b4be09bdb72ba374f6b5e": "F02",
            "7ff60aba1413fea17c8954e585d73ccc80b5b1f4ce56d93eed76983a9e7fd1eb": "F03",
        },
        evidence_key="refine_request_sha256",
        reason_pin="refine request pin mismatch",
        reason_case="refine case not approved",
        reason_rejected="refine request rejected",
    ),
    "join-meet": Operation(
        command="join-meet", stage_id="P01.join-meet",
        request_bundle="JoinMeetRequest", result_bundle="JoinMeetResult",
        decision="bound-join-meet",
        plan_scopes={
            "bf059e4c46d9f38834594a43ff6e77360870b96b281bf2fb9279153ef329c677": "J02",
            "3592cdb6bc43ed31c8390070c276db18de51652aada1805fca804a54abd0401f": "J03",
        },
        evidence_key="join_meet_request_sha256",
        reason_pin="join-meet request pin mismatch",
        reason_case="join-meet case not approved",
        reason_rejected="join-meet request rejected",
    ),
}


def approved_table_case(name):
    """The approved record of that name, or None. ED-67-2."""

    if type(name) is not str or name not in TABLE_CASE_NAMES:
        return None
    return _TABLE_CASES[name]


def approved_describe_case(name):
    """The approved describe record of that name, or None. ED-61-6."""

    if type(name) is not str or name not in DESCRIBE_CASE_NAMES:
        return None
    return _DESCRIBE_CASES[name]


def count_operation():
    """Built when asked, so that the accepted constants are read at that moment."""

    return Operation(
        command=COMMAND, stage_id=STAGE_ID,
        request_bundle=REQUEST_BUNDLE, result_bundle=RESULT_BUNDLE,
        decision="bound", plan_scopes=PLAN_SCOPES,
        evidence_key="count_request_sha256",
        reason_pin="count request pin mismatch",
        reason_case="count case not approved",
        reason_rejected="count request rejected",
    )


def operation_of(case):
    """The operation of a case record, or None. Only the exact type decides.

    No text of the object is read, and there is no global switch. ED-61-2.
    """

    if type(case) is CountCase:
        return count_operation()
    if type(case) is DescribeCase:
        return Operation(
            command="describe", stage_id="P01.describe",
            request_bundle="DescribeRequest", result_bundle="DescribeResult",
            decision="bound-describe", plan_scopes=DESCRIBE_PLAN_SCOPES,
            evidence_key="describe_request_sha256",
            reason_pin="describe request pin mismatch",
            reason_case="describe case not approved",
            reason_rejected="describe request rejected",
        )
    if type(case) is TableCase and type(case.command) is str:
        return _TABLE_OPERATIONS.get(case.command)
    return None


def commands_by_decision():
    """Every integrated command of P01, by the decision that binds it. ED-67-3."""

    found = {"bound": COMMAND, "bound-describe": "describe"}
    found.update({op.decision: name for name, op in _TABLE_OPERATIONS.items()})
    return found


def case_folders():
    """The store folder of every approved case. A folder belongs to one case only."""

    records = [approved_case(name) for name in CASE_NAMES]
    records += [approved_describe_case(name) for name in DESCRIBE_CASE_NAMES]
    records += [approved_table_case(name) for name in TABLE_CASE_NAMES]
    return {record.folder for record in records}


def exact_same(left, right):
    """Equal value and exact type, at every depth of a tuple.

    In Python, True equals 1 and 1.0. That is not the same value here. ED-61-4.
    """

    if type(left) is not type(right):
        return False
    if type(left) is tuple:
        return len(left) == len(right) and all(map(exact_same, left, right))
    return left == right


def same_case(left, right):
    """Both are case records of one type, and every field is exactly the same."""

    return (
        type(left) is type(right) and type(left) in (CountCase, DescribeCase, TableCase)
        and all(map(exact_same, left, right))
    )


def is_approved(case):
    """Trusted by equality with the coordinator's own record. ED-48A-3."""

    if type(case) is CountCase:
        return same_case(case, approved_case(case.name))
    if type(case) is DescribeCase:
        return same_case(case, approved_describe_case(case.name))
    if type(case) is TableCase:
        return same_case(case, approved_table_case(case.name))
    return False
