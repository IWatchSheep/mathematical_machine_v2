"""Fixture documents of the full machine: M, its integer twin, and the variants.

README §G.7, §G.7.3, §G.8, §F.5.1. Each function returns the tables of one
project10.io FixtureDocument. Supplied data only; no expected answer.
"""

from fractions import Fraction as F

from master_example import m


def fixture(name, *, sounds=None, piece=None, path=None, step_groups=None, **setting):
    """M with named changes. ``None`` for a setting leaves the column out."""

    story = m.story(m.PATH if path is None else path, step_groups)
    values = {"fixture_id": name, "fit_mode": "G", "modes": ["G", "S"], "composition": m.COMPOSITION}
    values.update({key: value for key, value in setting.items() if key not in ("valence", "reference_c")})
    return {
        "setting": [{key: value for key, value in values.items() if value is not None}],
        "rows": m.ROWS, "sounds": m.SOUNDS if sounds is None else sounds,
        "piece": [dict(m.PIECE, **(piece or {}))], "pairs": [{"pair_id": "units", "m_id": "a", "n_id": "b"}],
        "states": story["states"], "edges": story["edges"], "goals": story["goals"], "path": story["path"],
        "step_groups": story["step_groups"], "valuation": [{
            "episode_ref": "episode", "valence": setting.get("valence", "success"), "reference_c": setting.get("reference_c", 2),
        }],
    }


def master():
    """Fixture M, with the catalogue of §G.7.1 and the correspondences for n = 6."""

    found = fixture("M", correspond_n=6)
    found["items"] = [{"item_id": item, "attribute": a} for item, have in m.CATALOGUE.items() for a in have]
    found["complements"] = [{"attribute": a, "complement": b} for a, b in m.COMPLEMENTS]
    found["implications"] = [{"implication_id": i, "premise": p, "conclusion": c} for i, p, c in m.IMPLICATIONS]
    return found


def twin():
    """The integer twin: the same skeleton (8, 12, 6) with w1 = 1. 05 Prop 13.1."""

    sounds = m.sounds("row2", [("0", "4")], [("4", "8")]) + m.sounds(
        "row3", [("8", "11")], [("11", "14")], [("14", "17")], [("17", "20")])
    return fixture("Twin", sounds=sounds, piece={"span_end": F(26), "terminal_end": F(26)})


def moved(name, by):
    """S-1 (+4) and S-2 (-3): every time of M moved by one constant. §G.7.3."""

    piece = {key: m.PIECE[key] + by for key in ("span_start", "span_end", "terminal_end")}
    return fixture(name, sounds=m.shifted(m.SOUNDS, F(by)), piece=piece)


def other():
    """The same skeleton as M, and another value for everything it forgets. M-H4."""

    sounds = [dict(row, start=2 * row["start"] + F(1, 2), end=2 * row["end"] + F(1, 2), attribute="soft") for row in m.SOUNDS]
    found = fixture(
        "Other", sounds=sounds, piece={"span_start": F(1, 2), "span_end": F(53, 2), "terminal_end": F(53, 2)},
        fit_mode="S", composition=[3, 2, 1], valence="disappointment", reference_c=None,
    )
    def renamed(state):
        return "T" + state
    for name, columns in (("states", ("state",)), ("edges", ("from_state", "to_state")), ("goals", ("state",)), ("path", ("state",))):
        found[name] = [dict(row, **{column: renamed(row[column]) for column in columns}) for row in found[name]]
    return found


def variants():
    """name -> fixture tables, for every end-to-end fixture beside M and the twin."""

    first = [("0", "5/4"), ("5/4", "2")]
    gap = [("0", "1/2"), ("3/2", "2")]
    row3 = m.sounds("row3", *m.ROW3)
    return {
        "E2": fixture("E2", composition=[3, 2, 1], reference_c=None),
        "E3": fixture("E3", valence="disappointment"),
        "E4": fixture("E4", composition=[3, 2, 1], valence="disappointment", reference_c=None),
        "E5": fixture("E5", path=m.PATH[:4], valence=None, reference_c=None),
        "S1": moved("S1", 4), "S2": moved("S2", -3),
        "S1c": dict(moved("S1c", 4), setting=[dict(fixture("S1c")["setting"][0], cycle_start=F(8))]),
        "N4": fixture("N4", piece={"terminal_end": F(53, 4)}, reference_c=None),
        "N5a": fixture("N5a", piece={"terminal_end": F(10)}, reference_c=None),
        "N5b": fixture("N5b", piece={"terminal_start": F(21, 2)}, reference_c=None),
        "N6": fixture("N6", path=m.PATH + ["B3", "B"], step_groups=m.STEP_GROUPS, valence=None, reference_c=None),
        "N7": fixture("N7", path=["A", "M", "B1", "B2", "B3", "B"]),
        "N10": fixture("N10", valence=None),
        "Mprime": fixture("Mprime", sounds=m.sounds("row2", first, m.ROW2[1]) + row3),
        "Gap": fixture("Gap", sounds=m.sounds("row2", gap, m.ROW2[1]) + row3),
    }
