# PROJECT-01 — Independent flowchart specification

Status: proposed design, pending joint consistency review and Author approval. Source: original README SHA-256 7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78. Mathematical nodes derive from 05 §§1–3, 6, 05a P2, active §C and §F.3. Input representation and error branches below are engineering choices aligned with Q4, not theorems. The charts specify observable mathematical logic, not a mandated internal algorithm.

## F1 — Construction and inverse maps (05 Def 1.1, Bij 2.1)

```mermaid
flowchart TD
 A[Input] --> B{Cuts or composition?}
 B -->|Cuts| C{Exact positive integer N and permitted cut container?}
 C -->|No| X[Reject malformed input]
 C -->|Yes| D{Each cut exact integer in 1 to N-1 and no repeated supplied cuts?}
 D -->|No| X
 D -->|Yes| E[Sort cuts without mutating input]
 B -->|Composition| F{Ordered nonempty sequence of positive exact integers?}
 F -->|No| X
 F -->|Yes| G[Sum all parts]
 G --> H{Explicit N absent or valid and equal to sum?}
 H -->|No| X
 H -->|Yes| I[Form proper prefix sums excluding final total]
 E --> J[Immutable valid chain N and cuts]
 I --> J
 J --> K[Boundaries: 0, increasing cuts, N]
 K --> L[For each adjacent pair return left boundary and positive difference]
 L --> M[Return ordered parts and zero-based block indices]
```

For cuts access return the stored increasing tuple. For describe return chain, blocks and classification. Empty cuts are valid, empty parts are not. Wrong type (including bool) gives TypeError; bad numeric domain, repeated cuts, empty composition or inconsistent total gives ValueError. Cut containers: set/list/tuple; parts: list/tuple. Explicit N validation must distinguish omission from a supplied invalid value. Stored records must enforce invariants at every public construction boundary; immutability alone is insufficient.

## F2 — Classification and equal partition construction (05 Bij 3.1)

```mermaid
flowchart TD
 A[Valid chain] --> B[Obtain ordered positive parts]
 B --> C{All parts equal to first?}
 C -->|Yes| D[Equal: report length, count, composition]
 C -->|No| E[Unequal: report count and composition, length absent]
 F[Requested N and d] --> G{Both positive exact integers?}
 G -->|No| H[Reject malformed input]
 G -->|Yes| I{N divisible by d?}
 I -->|No| J[Return NoEqualPartition with N and d]
 I -->|Yes| K[Take all positive multiples of d strictly below N]
 K --> L[Return chain with those cuts]
```

## F3 — Enumeration and counting (05 Bij 2.1, 3.1)

```mermaid
flowchart TD
 A[Validate positive exact integer N] --> B{Valid?}
 B -->|No| X[Reject malformed input]
 B -->|Yes| C{Requested operation}
 C -->|All count| D[Return exact 2 to power N-1]
 C -->|All chains| E[Visit each subset of internal positions once]
 E --> F[Return one valid chain per subset]
 C -->|Equal chains or count| G[Visit each candidate divisor from 1 to N]
 G --> H{Divides N?}
 H -->|Yes| I[Retain divisor]
 H -->|No| J{More candidates?}
 I --> J
 J -->|Yes| G
 J -->|No| K{Count or chains?}
 K -->|Count| L[Return number retained]
 K -->|Chains| M[Construct equal partition for each retained divisor]
```

N=1 gives exactly one subset, the empty set. Enumeration may require exponential resources. The mask order and ascending divisor order are engineering choices; count does not require materializing chains. Positive divisors may also be returned directly.

## F4 — Binary operations (05 Def 3.2, Prop 3.3; 05a P2)

```mermaid
flowchart TD
 A[Two chain arguments] --> B{Both valid chain records?}
 B -->|No| X[Reject wrong type or invalid construction]
 B -->|Yes| C{Same N?}
 C -->|No| Y[ValueError]
 C -->|Yes| D{Operation}
 D -->|Refines| E{Every right cut in left?}
 E -->|Yes| T[Return true]
 E -->|No| F[Return false]
 D -->|Boolean join| G[Union of cut sets]
 D -->|Boolean meet| H[Intersection of cut sets]
 G --> R[Return valid chain]
 H --> R
 D -->|Equal join| I[Classify both chains]
 I --> J{Both equal?}
 J -->|No| K[Return undefined with left, right or both reason]
 J -->|Yes| L[Find greatest positive common divisor of block lengths]
 L --> M[Construct equal partition of that width]
 M --> R
```

The equal join is not union. For equal inputs the Boolean meet is the equal meet (width lcm); no duplicate meet is needed. P2 orders cuts by inclusion, block lengths in reverse divisibility and block counts by divisibility. Algorithms for union/intersection and gcd are engineering refinements, not new mathematical branches.

## Acceptance boundary

Compare both directions of the cut/composition bijection for N=1..8, equal partition lists, exact counts, lattice operations, domain results and invalid inputs. No music semantics, CLI, packaging or later component. Implementation must not precede approval.
