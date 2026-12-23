"""Availability registry and planned inventories. ED-4. ED-11. ED-19."""

# Fixture-mode edge policy from the approved test-only container notes.
TEST_EDGE_POLICY = {
    "E-AB": "required",
    "E-BC": "required",
    "E-AC": "optional",
    "E-AE": "required",
    "E-DE": "required",
    "E-AO": "optional",
}

TEST_FIELD_SOURCES = {
    "emit_a": (("seed", "fixture", None),),
    "emit_d": (("seed", "fixture", None),),
    "take_b": (("token", "edge", "E-AB"),),
    "join_c": (("mark", "edge", "E-BC"), ("token", "edge", "E-AC")),
    "pair_e": (("token", "edge", "E-AE"), ("chip", "edge", "E-DE")),
    "opt_o": (("seed", "fixture", None), ("token", "edge", "E-AO")),
}

TEST_COMMANDS = {
    "emit_a": ("FA", "ARequest", "AResult"),
    "emit_d": ("FD", "DRequest", "DResult"),
    "take_b": ("FB", "BRequest", "BResult"),
    "join_c": ("FC", "CRequest", "CResult"),
    "pair_e": ("FE", "ERequest", "EResult"),
    "opt_o": ("FO", "ORequest", "OResult"),
}

FIXTURE_PROJECT = {
    "FA": 1, "FB": 2, "FC": 3, "FD": 4, "FE": 5, "FO": 6, "P10": 10,
}


def project_number(component):
    if component in FIXTURE_PROJECT:
        return FIXTURE_PROJECT[component]
    digits = "".join(char for char in component if char.isdigit())
    if digits:
        return int(digits)
    return 99


def real_unavailability(component):
    if component == "P01":
        return "not-integrated"
    return "unavailable"
