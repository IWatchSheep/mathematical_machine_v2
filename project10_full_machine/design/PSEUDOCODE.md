# The full machine — pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

```
PLAN    admit each fixture document (the accepted SORT)
        stages_of(fixture): the commands that its supplied data are enough for
        requirements: for each planned stage, each edge of its request bundle
            the producer is planned                  -> one requirement, required or optional
            it is not planned and the edge is not optional -> refuse the plan

JUDGE   (nothing is written in this part; a fault is exit 1)               # D77-05
        input.json and a new output.json stand in one ordinary folder, which
          otherwise holds only fixtures/, each file named by its digest
        the configuration: three entries, each once; timeout 1 .. 86400000 ms
        run folder, work root, programs, own folder: ordinary, exact, separate
        pins: edge rules, program list, all thirteen rule documents        # O77-06
        then the request (exit 2), then every needed program: pinned manifest,
          exactly the listed files, each with its digest
        only now the work root is made

MACHINE admit the request; it must name this edge rule set and these fixture digests
        recompute the requirements; a difference    -> refuse, exit 2
        order the stages by their requirements; ties by fixture, component, command

        for each stage:
          E  for each requirement, the effect of the producer's schedule on this stage
               failed, not-run, routing-error        -> this stage is not-run
               blocked and required                  -> this stage is blocked
               blocked and optional                  -> a note, no contribution
               completed                             -> ROUTE
          R  ROUTE(edge, producer document):         # §G.4.4.4
               start, join, filter, expect, status, in the declared order
               a status that says "none"             -> edge blocked
               a wrong number of rows, an unknown status, a collision -> routing-error
               a routing-error in one pipeline wins over a block in another
             the same for the fixture document       # contribution "fixture"
          L  lineage: the sources of the producer's rows name the same document
             that the other edge used (§G.6, "the same run", "the same curve")
          A  ASSEMBLE: union of the contributions; a cell with two sources -> routing-error
             add one source reference for each copied row; full SORT of the request
          X  for each contribution, the fixture included, the seven checks, on the
             JSON text of both documents; what the contribution must hold is worked
             out again from the published bytes: list every combination of rows,
             keep those that the rules keep, compare every cell and reference
             then the whole request: nothing missing, nothing left over   # D77-04
          G  launch: copy the listed files of the judged program, each checked again,
             prepare, execute, store                 # accepted runner and store
             no exit 0, or not stored                -> failed
          P  the result names its pinned producer and version, this request, and a run
             that no other stage has; every source has a complete typed key, is one
             row of a known document, and is a source that the request had
             otherwise publication is refused        -> failed
        REPORT the rows of all stages
        AUDIT  follow every source reference of every document again, and compare
               the stored bytes; any problem         -> exit 1, no report
        P10.V1 to P10.V5 on the report rows          -> exit 1 when one fails
```
