"""Coordinator-held pins of the real P01.count binding. ED-37B-3. CONTAINER.md.

These are constants of the binding. They are never read from the caller's
configuration, because a digest supplied beside its own bytes proves nothing.
Changing one is a reviewed change of the binding.
"""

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
