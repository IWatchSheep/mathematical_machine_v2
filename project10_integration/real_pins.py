"""Coordinator-held pins of the real P01.count binding. ED-37B-3. CONTAINER.md.

These are constants of the binding. They are never read from the caller's
configuration, because a digest supplied beside its own bytes proves nothing.
Changing one is a reviewed change of the binding.

The extension to n = 1, 4, and 12 follows p01_count_extension_design. ED-48-2.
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


def same_case(left, right):
    """Both are case records, and every field has the same exact type and value."""

    return (
        type(left) is CountCase and type(right) is CountCase
        and all(type(a) is type(b) and a == b for a, b in zip(left, right))
    )


def is_approved(case):
    """Trusted by equality with the coordinator's own record. ED-48A-3."""

    return type(case) is CountCase and same_case(case, approved_case(case.name))
