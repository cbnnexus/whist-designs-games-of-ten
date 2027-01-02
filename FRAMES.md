# Whist frames for games of ten

Here $q$ is a prime power. A frame of type $h^q$ has $q$ groups of $h$ players. Each group has $h$ partial rounds, each partitioning its complement into games of five pairs. No two players in one group meet. Two players from distinct groups meet as partners once and opponents eight times. See [Abel, Costa, Finizio and Greig, Definitions 1.1 and 2.4](https://combinatorialpress.com/article/jcmcc/Volume%20061/vol-061-paper%201.pdf#page=4).

## Results

In addition to the explicit cases in the [schedule table](README.md), we obtain the following sufficient conditions. Put $M(e)=(10e^{10})^2$. The large-field conclusions concern the frame structure. Existence of one-bye schedules alone at those large orders already follows from Theorem 4.5 of the reference.

| Group size $h$ | Condition on $q$ | Lower bound | Argument |
|---|---|---:|---|
|10|1 modulo 4|13|six powers|
|50, 70, 100|1 modulo 4|$M(2)$|layer exchange and doubling|
|90|3 modulo 4|$M(2)$|layer exchange|
|40|3 modulo 4|11|sign tables and the 40-player design|
|50|1 modulo 10|11|50-player design|
|30, 50, 60|3 modulo 4|$M(2)$|quadratic templates|
|10, 30, 40, 60|5 modulo 8|$M(4)$|quartic templates|
|10|7 modulo 12|$M(6)$|two layers|
|10|9 modulo 16|$M(8)$|two layers|
|10|17 modulo 32|$M(16)$|two layers|
|70|1 modulo 8|$M(4)$|two layers|
|40|$1+8s$ modulo $16s$, $s\ge2$ a power of two|$(80s^{10})^2$|two shifts|

Run `python -I -S verify.py --frames`. The finite tests in this file are part of the proofs. The small schedules are also checked in full, independently of the general bounds.

## Filling a frame

Add one common extra player. In each group use a one-bye design of order $h+1$, appending the rounds with ordinary byes to the $h$ partial rounds missing that group bijectively. Unite the rounds resting the extra player into one final round. Every pair belongs to exactly one filler or is covered by the frame alone, giving a design of order $hq+1$.

For $h+1$ prime, use the cosets of the multiplicative subgroup of order ten, pairing opposite elements and developing by addition. Each nonidentity ratio $r$ in the subgroup gives every nonzero ordered difference once since $x\mapsto(1-r)x$ is bijective. Ratio $-1$ supplies the partnerships. For example the 31-player filler pairs $\pm3^{j+3i}$ for $0\le i<5$ in game $j=0,1,2$. For $h=50$ take Example 1.8. Translate the five games in `51_filler` modulo 50 fixing 50, and add the round of residue classes modulo five partnering players 25 apart. The program verifies all fillers.

## Construction from full rounds

For $h=40,50$, take a full-round design on $h$ labels. In `seeds.json` under `frames`, the entry `40_11_full` gives Example 1.7, developed by addition modulo 39 fixing 39. For `50_41_full`, encode $(i,j)$ by $7i+j$ and develop by all translations of the plane over $\mathbb F_7$, fixing 49. The 49 rounds give a simple design on 50 players. The verifier counts all pairs in these two designs directly.

Use players $(a,x)$ with label $a$ and $x\in\mathbb F_q$, grouped by $x$. For $q\equiv1\pmod{10}$, replace each game in each full round by $q-1$ games, assigning ten distinct nonzero coefficients to its positions and multiplying them by each nonzero scalar for the field coordinates. Each resulting partial round partitions the complement of group zero. Each meeting of two labels supplies each nonzero field difference once. In a final partial round, separately at each label, take the same multiplicative cosets with opposite partners as in the prime filler. The ratio argument works over the entire field and covers equal-label pairs. Translate every round by every field element. Each occurrence of a difference gives a unique translate onto the target pair. This proves the assertion, an application of Theorem 2.16. At $(h,q)=(50,41)$ the coefficients are 1 through 10.

## Reading the field templates

In `seeds.json` the other entries under `frames` have keys `h_q`. Decode a seed integer as $(ht+a)q+x$, where $t$ is the starter number, $a$ the label and $x$ the field coordinate. The ten-label entries omit the $t$ offset. The field is prime except at 25, where $5i+j$ represents $iz+j$ with $z^2=z+3$ over $\mathbb F_5$ and generator $z$.

In the following table $H$ is the additive group of inner labels. Encode products lexicographically with last coordinate fastest. With two starters $a=L\ell+u$ with $L=|H|$, layer $\ell=0,1$ and inner label $u$. With one starter $a=u$. A product of binary coordinates uses componentwise addition modulo two.

| $h$ | Template $q$ | $H$ | Label map $B$ | $r$ | Half games, indexed from 0 |
|---:|---|---|---|---:|---|
|10|173|$\mathbb Z_{10}$|identity|4|none|
|10|73, 79, 113|$\mathbb Z_5$|multiply by 2, 4, 2 respectively|2, 3, 4|last $2r$|
|30|31, 59|$\mathbb Z_{15}$|multiply by 11|1|first four|
|30|13, 29|$\mathbb Z_{15}$|multiply by 2|1|first four|
|40|23, 67|$\mathbb Z_8\times\mathbb Z_5$|multiply first coordinate by 3|1|first two|
|40|29|same|same|2|first four|
|50|19, 71|$\mathbb Z_5^2$|negate first coordinate|1|first four|
|60|19, 23|$\mathbb Z_2^2\times\mathbb Z_3\times\mathbb Z_5$|exchange binary coordinates|1|first two|
|60|29|same|same|2|first four|
|70|25|$\mathbb Z_{35}$|multiply by 13|1|first two|

For ten labels and two starters the first $r$ games belong to starter 0 and the rest to starter 1. The case $40^{17}$ has a separate rule below.

Choose generator $g=5,3,3$ for $q=73,79,113$ respectively, $g=2$ for $q=13,29,173$, and the least positive primitive root in the remaining prime fields. Apply

$$T(u,x)=(Bu,g^r x)$$

leaving the layer fixed. Put $m=(q-1)/r$. Use powers 0 through $m-1$ on each game, stopping at $m/2-1$ for half games. A half game returns under $T^{m/2}$ as a set of teams, so counts in a half development equal half the full counts. The program checks the return and distinct nonzero field entries in every seed. Translate each resulting starter by every inner label and by every field element. This gives $h$ partial rounds missing each group. The program numbers the resulting players by $hx+a$.

In the frame check each partial round partitions the complement of its group. For each cross-group pair we check the two multiplicities directly. Equivalently, before translations, count ordered differences $(u-v,x-y)$, retaining both ordered layer indices when present. Each possible key with $x-y\ne0$ must occur once among partners and eight times among opponents across all starters, since exactly one translation takes each occurrence to the specified pair. For $30^{13}$ this gives 720 keys, with two starters of 36 games each. This case only uses the finite test.

## The 40-label rule for every prime power congruent to 3 modulo 4 from 11 on

Use $H,B$ from the 40-label row. Under multiplication of the field coordinate by $s$, apply $B$ if $s$ is nonsquare. Each point outside group zero, or each ordered difference with nonzero field entry, belongs to an orbit of length $q-1$. For $(a,x)$ its name is $a$ if $x$ is square and $Ba$ otherwise, obtained by normalizing $x$ to 1.

Choose five nonzero field elements distinct up to sign and append their negatives in order to form $C_1,\ldots,C_{10}$. A row of `patterns` gives five games with code $11a+i$ for $(a,C_i)$. The first two games are fixed as matchings under $(a,x)\mapsto(Ba,-x)$. Develop these by one representative of each pair of opposite multipliers, and the others by all multipliers. As $-1$ is nonsquare, it suffices to weight the five games by $1,1,2,2,2$. At each of the 40 names the point weight must be 2, the partner difference weight 2 and the opponent difference weight 16. Dividing by two proves the required counts. The finite test `check_pattern` checks all of this, using only quadratic signs of entries and differences.

Write $p$ for the characteristic. It is 3 modulo 4 and the extension degree is odd, so signs restrict to ordinary quadratic signs on the prime field.

* For $p>11$, encode nonsquareness of $2,3,5,7$ by bits 0 through 3. Take $1,2,3,4,5$ unless the mask is 9. Then use $1,2,3,4,7$ and add bit 4 for nonsquareness of 11. All magnitudes through 14 needed in the latter case factor over those primes, since 13 does not occur. Here $p\ge19$.
* For $p=3,7$ restrict to an additive subspace of dimension 3, 2 respectively over the prime field. There is room by the order restriction. In lexicographic order take the first nonzero representative of each one-dimensional subspace. The signs there determine all other signs by scalar multiplication. On all $2^{13}$ or $2^8$ masks close under cycling coordinates, adding the second coordinate to the first, and multiplying the first by $-1$ or 3 for $p=3$ or 7 respectively. These invertible basis changes suffice, whether or not they generate the entire linear group. The minima of the resulting orbits are $0,16,50,182$ or $0,2$ respectively, as enumerated by `subspace`. Add $10000p$ for the file key. For $p=3$ choose representatives numbered $0,1,4,5,8$ starting at zero. For $p=7$ take the first representative and its double and triple, then the second and its double.
* For $p=11$ use the full-round construction, since $q\equiv1\pmod{10}$.

Thus 23 finite sign patterns and the 40-player ingredient suffice.

## Transferring templates to larger fields

### Choosing field coordinates

Let $e>1$ divide $q-1$. For $d$ distinct roots $u_i$ with $1\le d\le10$, prescribe the discrete log of each $x-u_i$ modulo $e$ relative to a primitive element. The prescriptions can all be met for $q\ge M(e)$.

Indeed choose a multiplicative character $\chi$ of order $e$, taking the primitive element to $\omega$. At $y\ne0$ the indicator for class $c$ is the average of $(\chi(y)\omega^{-c})^j$ over $0\le j<e$. Multiply the filters, excluding the roots. The constant term before division contributes $q-d$. Each other term sums the character of a product of powers of distinct monic linear factors, up to a scalar of modulus one. At least one exponent is strictly between 0 and $e$, so the polynomial cannot be an $e$th power. With $b$ active roots, the [multiplicative Weil bound, Akbary, Ghioca and Wang, *On permutation polynomials of prescribed shape*, Theorem 2.1](https://people.math.carleton.ca/~wang/papers/distributionPP.pdf#page=4) gives a complete sum of modulus at most $(b-1)\sqrt q$. Removing the inactive roots costs at most $d-b$ more. Thus the number of choices is at least

$$\frac{q-d-(e^d-1)(d-1)\sqrt q}{e^d}>0,$$

since $\sqrt q\ge10e^{10}$. The argument also allows different indices dividing $e$ by using corresponding powers of $\chi$ and replacing $e^d$ by the product of indices in this estimate.

Choose each full game's entries successively, prescribing the class of each coordinate and its differences from prior entries. There are at most ten roots including zero. In each half game the halfway power negates field coordinates and acts on labels by a fixed involution or the identity. Keep the original labels, team positions and opposite slots. Choose one representative of each pair of opposite field entries, prescribing differences from both signs of earlier representatives. This uses at most nine roots, all distinct by induction. The class of $-1$ agrees between template and target in each use below. Reversed differences and simultaneous negations are therefore consistent. The difference within a pair of opposite entries needs separate attention because of the factor 2.

### Why the counts persist

Use $B,r$ from the template table. In each application $B^{e/r}=1$ and $e$ divides $q-1$. The action $T$ has order $m=(q-1)/r$. For a point or difference with nonzero field component $x$, write its logarithm as $rj+c$, $0\le c<r$. Its orbit is specified by $c$ and the inner label or inner label difference acted on by $B^{-j}$, keeping the layer data. Keep the starter number for point counts. The log modulo $e$ suffices. Every such orbit has length $m$, and a full development covers each value in it once per occurrence. Half games contribute half of that because the halfway map preserves the matching. Its action on labels is identical in source and target by the congruences below.

For ordered pairs themselves the orbit statement uses **both inner-label and field translations** as well as $T$. Given two pairs with equal names, the ratio of their field differences fixes the multiplier power uniquely modulo $m$. The first point then fixes both translations and the name ensures the second point matches. Consequently the complete finite frame tests imply exactly the orbit counts used here. The field coordinates can be replaced independently in each seed whenever these names are preserved, with the following treatment of opposite pairs.

* **Quadratic case.** For $h=30,50,60$ and $q\equiv3\pmod4$ take $e=2$. Use the template in the corresponding pair $(31,59),(19,71),(19,23)$ for which the sign of 2 agrees with the target. Each pair covers both signs. The halfway power acts by $B$ and field negation. The factor 2 in opposite differences now has the correct sign.
* **Quartic case with $q\equiv5\pmod8$.** Take $e=4$. At $h=10$ use 173 with no half games. For $h=30,40,60$ use 29. Both fields have $-1$ in class 2. The target has odd extension degree and characteristic 5 modulo 8, so 2 is nonsquare by the supplementary law for 2. Invert the generator if needed to put 2 in class 1, as in the template. This takes care of opposite differences. At 30 the halfway action on inner labels is multiplication by 4 modulo 15. At 40 and 60 it is $B$. For clarity the kernel of multiplication by 5 modulo 15 equals the image of multiplication by $-3$, namely $\{0,3,6,9,12\}$. The proof only needs the checked matchings and counts.
* **Two layers of five.** For $q$ congruent to 7 modulo 12, 9 modulo 16 or 17 modulo 32, take $(e,q_{\rm template})=(6,79),(8,73),(16,113)$ respectively. Here $(q-1)/e$ is odd, so $-1$ has class $e/2$ and $B^{m/2}$ negates the inner label. The second starter consists exclusively of opposite teams $(\ell,u,x),(\ell,-u,-x)$, as checked in `starter_rows`. It stays a partition because point names are preserved. Its ordered partner differences at each layer are $(2u,2x)$, exhausting all allowed same-layer differences once by invertibility of doubling. Every other difference in that starter has a prescribed class. The first starter has only full games. Thus the class of 2 needs no restriction.
* **Two layers of 35.** For $q\equiv1\pmod8$ take $e=4$ with template 25. Multiplication by 13 modulo 35 has order four, so the halfway power fixes labels and negates field entries. Since $-1$ has class zero, the two opposite entries have identical labels. Their inner difference is zero, with the same layer at both ends. Here $r=1$, so its name is independent of the class of 2.

This proves the transferred families using the bounds in the first table.

## Two shifts for 40 labels

The seed list `40_17` uses $a=5b+u$ for $(b,u)\in\mathbb Z_8\times\mathbb Z_5$. Index the ten games from zero. Take $c=0$ for the first five and $c=1$ for the rest. Apply $(b,u,x)\mapsto(b+c,u,9x)$ over the field of order 17 for eight steps starting with the identity, or four steps for games 0, 1, 5, 6. As before, translate in both labels and the field. The frame check gives 680 partial rounds. The 41-player filler gives 46,308 distinct games in the resulting schedule.

Write $x=3^{t+2j}$ with $t\in\{0,1\}$ and $j$ modulo eight. Weight each half game by one and each full game by two. The tests in `starter_rows` and `test_two_shifts` verify the following.

1. The ten field entries per game are distinct and nonzero. Each half game returns as a matching under $(b,u,x)\mapsto(b+4c,u,-x)$.
2. At fixed $u,c$, the bit $t$ equals $c$ plus the indicator of $u<2$ modulo two. Each value of $b-cj$ modulo eight occurs there with weight two.
3. Record the two label differences and the parity of the base-three exponent of the field difference. Each of the 80 keys has partner weight two and opponent weight sixteen.

Now let $q-1=8sm$ with $m$ odd and $s\ge2$ a power of two. Use a primitive element $g$. For each even $h$ with $0\le h<s$ make one copy of each seed. In that copy prescribe

$$\log_g X\equiv h+t+sj\pmod{8s}.$$

Prescribe each field difference exponent modulo $s$ to be $h$ plus its old parity. In half games keep opposite entries as $X,-X$ and omit the prescription within each such pair. Negation adds $4s$ modulo $8s$, as required for the opposite slot. Reversal leaves difference classes unchanged. For $d$ roots the product of indices is $D=8s^d$. By the mixed-index estimate the number of choices at each step is at least

$$\frac{q-d}{D}-\frac{(D-1)(d-1)\sqrt q}{D}>0$$

when $\sqrt q\ge80s^{10}\ge10D$. Below this sufficient bound there is no guarantee that a particular primitive element admits the prescribed lifts. The case $q=17$ uses the explicit seeds directly.

Develop by $(b,u,X)\mapsto(b+c,u,g^sX)$ for $8m$ steps, or $4m$ in half games. Step $4m$ adds $4c$ to the first label and negates the field coordinate, preserving each half matching. Given a target field exponent, parity determines $t$ and thereby $c$ for fixed $u$. Reduction modulo $s$ then fixes $h$. Write that exponent as $h+t+sJ$. The unique step from an entry to the target field coordinate modulo $8m$ gives first label $(b-cj)+cJ$ modulo eight. Test 2, with weights divided by two, gives the required partition.

In differences the shift cancels. A full development covers its whole field class exactly once. Over even $h$ each ordered pair covers all classes of its old parity. Within an opposite pair the actual exponent is $h+t+\log_g2$ modulo $s$. Both fields have 2 square since their orders are 1 modulo 8, by the supplementary law in odd extension degree and because prime-field units are squares in even degree. Hence these pairs also cover exactly the correct parity classes. Test 3 gives the required counts after division by two. Translation and filling finish the proof.

## Layer exchange on nonsquares

Use the paired seeds in `verify.py`.

**Claim.** There exist (2,10) whist frames of types 70^17 and 90^19 and simple (2,10) GWhD(1191) and GWhD(1711). This gives n=119 and 171 in Theorem 4.5, pp. 17–18 of [Abel, Costa, Finizio and Greig (2007)](https://combinatorialpress.com/article/jcmcc/Volume%20061/vol-061-paper%201.pdf). More generally there are whist frames of type 70^q, hence GWhD(70q+1), for every prime power q congruent to 1 modulo 4 with q at least 104857600. The same lower bound gives 90^q and GWhD(90q+1) for prime powers q congruent to 3 modulo 4.

### Finite certificate

Use (m,q,g)=(35,17,3) with G1191 or (45,19,2) with G1711. Here g is a primitive field generator. Each entry encodes
`((2t+l)m+u)q+x`, with starter index t and layer l each 0 or 1, u a label from 0 through m-1 and x a nonzero field element. For m=35 use Z/35 for label arithmetic. For m=45 the group is **Z/15 × Z/3**, with label u=a+15b encoding (a,b). The actual players are (l,u,x) with all field values allowed, in groups indexed by x. Each inner pair is a team. Keep the starters separate. Develop each seed by powers of
`T(l,u,x)=(1-l,u,gx)`, using exponents from zero up to but excluding (q-1)/2 in the first two games, q-1 in every other game. For the first two the halfway power preserves the paired game, interchanging opposite field entries.

Each starter partitions the points with x nonzero. For every ordered pair in a game form (l,l',u-u',x-x'). Across both starters the 2240 or 3240 possible tuples respectively with last component nonzero occur once each among partners and eight times each among opponents. These are exact finite counts checked by the program. Translate both starters by all (s,f) in the last two coordinates. Each occurrence translates uniquely to any ordered pair with that tuple. This gives the frame, with 2m partial rounds missing each group f, indexed by r=mt+s.

For m=35 in group f use label lm+u and give the common extra player label 70. In Z/71 take the seven games indexed by j=0,...,6, with pairs {a,-a} for a=7^(j+7i) and i=0,...,4. These are the cosets of the order-ten subgroup since 7 has order 70. For each ratio other than 1 in that subgroup the ordered differences cover every nonzero element once. Ratio -1 gives the partners. Translate by r for the round resting r. Append round r to the corresponding partial round for f, collecting round 70 across all groups into the last round. This handles exactly the outstanding pairs, those in a common group or with the extra player. Every player rests once. For m=45 use the identical procedure with extra player 90. Take the three rows in the variable base in filler for h=90, pair adjacent entries starting at the first, multiply by each of 1,16,74 modulo 91 and translate all nine games by r. This is the 91-player filler from Example 1.6 of Abel et al. Check directly that 1 through 90 occur once before translation and each nonzero ordered difference occurs once among partners and eight times among opponents. Thus round r rests r and the same argument applies. The verifier groups the prime cosets by tenth power, which only changes the ordering of games and pairs. The full checks include all 141729 and 292581 different ten-player sets respectively.

### Why quadratic signs suffice

Write e(z)=0 for a nonzero square and 1 for a nonsquare. Use addition modulo two on layers. In a seed give weight one to an occurrence in a half game and two otherwise. The following finite tests are in layer_check.

* Each (t,l+e(x),u) has weight two. The ten field entries in each game are distinct and nonzero.
* For every ordered pair of distinct entries in a game put d=x-x'. Each (l+e(d),l'+e(d),u-u') has partner weight two and opponent weight sixteen.
* Among just the directed pairs exchanged by the halfway power in the first two games, each first normalized layer occurs twice for partners and eight times for opponents. For these pairs the normalized layers differ by e(-1) and u-u'=0.

For any given nonzero field coordinate (respectively difference), the exponent taking an entry (respectively ordered pair) there is unique in a full orbit. Its parity determines the layer exchange. Thus the first two tests give the point and pair counts after development, dividing weights by two because the half games have a paired symmetry. This applies over every field used below.

In the new field prescribe the signs of each entry and each pair difference from the seed. In a half game use opposite field entries at mates under the halfway power, and omit prescriptions for differences within those mates. Those differences are twice the corresponding entries. Even if the sign of 2 changes, the last test shows that exchanging the two corresponding normalized classes leaves both counts unchanged. Negation has the same sign in both fields.

Choose entries successively in each full game. For each half game choose five representatives, requiring both sums and differences with earlier representatives. The centers are zero and the earlier entries (both signs for half games), all distinct by construction, at most ten in total. The [quadratic character bound of Weil as given by Conrad, Appendix A, (A.1)](https://kconrad.math.uconn.edu/blurbs/ugradnumthy/QuadraticResiduePatterns.pdf#page=6) guarantees the required signs. Indeed for r centers expand the product of the r factors (1 plus the prescribed sign times the quadratic character of the shifted variable), divided by 2^r. Off the centers the constant term contributes (q-r)/2^r. A nonempty subset of d shifts gives a monic squarefree polynomial and the complete sum has magnitude at most (d-1) sqrt(q). Removing the other centers adds at most r-d to this. Thus there are at least (q-r)/2^r - (r-1) sqrt(q) choices, positive since sqrt(q) >= 10240. This proves the transfer. Simplicity is asserted only for the two explicit schedules. The large filled sizes already follow from the 2007 theorem. The frame and its parameters are the point of the general statement.

### Doubling the 50-label example

**Further claim.** There are frames of types 50^17 and 100^17 and simple schedules for 851 and 1701 players. The latter gives n=170 in the same list. For every prime power q congruent to 1 modulo 4 with q at least 104857600 there are frames of types 50^q and 100^q and thus GWhD(50q+1) and GWhD(100q+1).

In G1701 decode an integer as
`(((2t+b)2+l)25+u)17+x`
where t ranges from 0 through 3, b and l are bits, u is modulo 25 and x is nonzero modulo 17. Here and below juxtaposition of parenthesized factors means multiplication. For the 50-label example take only the first eleven games (t=0 or 1), deleting b from each point. This is exactly the construction above with m=25, q=17, g=3, with 1600 ordered types. Use the 51-player filler of Example 1.8 of Abel et al., given by 51_filler in seeds.json and the function filler. Translate the five rows of 51_filler by r modulo 50 fixing 50, then use the five cosets modulo 5 paired at distance 25 for the last round. The filler itself and all the required weighted tests can be checked directly. Its use yields 72335 distinct games for 851 players.

For the 100-label case use all 22 games. The four separate starters indexed by t develop by the same layer exchange (l,x) to (1-l,3x), leaving u,b fixed. For each game include also the copy complementing b throughout. Use eight exponents starting at zero for games with zero-based indices 0,1,11,12 and the full sixteen for the others. The four short seeds are invariant as paired games under negating x together with a constant bit shift on b (possibly zero), so the set of two copies is invariant under the halfway power. The function double_check verifies this symmetry and the following tests.

* The four starters separately partition the points with x nonzero. Each ordered type (b,b',l,l',u-u',x-x') with x unequal to x' occurs once among partners and eight times among opponents, for 6400 types. Translate u and x as before, indexing the partial rounds for each hole by r=25t+s. Label the hole by (2b+l)25+u with extra player 100. Use the same prime filler construction with 101 in place of 71, primitive generator 2, ten games and exponent j+10i. This gives all 289170 distinct games.
* With the earlier weights each (t,l+e(x),u) has weight two, since including both complements supplies both b values. Each (l+e(d),l'+e(d),u-u',b+b') has partner weight two and opponent weight sixteen. The sum of bits here is modulo two. A specified b,b' with this sum selects a unique complement. For the directed pairs exchanged by the half symmetry, every combination of first normalized layer and b+b' occurs twice among partners and eight times among opponents. As above, these are exactly the pairs that can change normalized class when the sign of 2 changes. The same quadratic proof therefore transfers both frames. No simplicity claim for the transferred families is needed.

### Six powers suffice for 10^q

**Uniform theorem.** For every prime power q congruent to 1 modulo 4 with q at least 13 there is a (2,10) whist frame of type 10^q and hence a GWhD(10q+1). In particular this gives a single rule for 17, 73, 113 and 173 on the original list. All four also have individual solutions in the schedule table. This part has no asymptotic bound or character sum dependency.

Use the same two-layer construction with m=5. Choose a primitive field element g. Take just twelve possible field entries, indexed by 2a+s for 0 ≤ a ≤ 5 and s in {0,1}, meaning (-1)^s g^a. These are distinct because the halfway exponent is at least six. As before e is zero on squares and one on nonsquares. Negation preserves e and e(g)=1.

Make an eleven-bit word M (bit 0 least significant). Bit 0 is e(2). Bits 2d-1 and 2d for 1 ≤ d ≤ 5 are e(1-g^d) and e(1+g^d), respectively. The quantities are nonzero. For d=1 and 2 the bit at 4d-1 is the sum modulo two of the bits at 2d-1 and 2d by factoring 1-g^(2d). This leaves 512 words. It does not matter whether every one occurs. The table POWERS629 in verify.py gives a certificate for each of these words.

Read the line starting with M. Number the next twenty entries from 0 to 19. Positions 0–4 and 5–9 represent two half games in starter zero, and 10–19 are a full game in starter one. The u labels in order are

    0 1 1 4 4   0 2 2 3 3   0 1 2 3 4 0 1 2 3 4

Decode the integer at position i as (2a+s) + 12l + 24(2j+f). The player is (l,u,(-1)^s g^a), partnered with position j with its field entry multiplied by (-1)^f. In half games include both signs of each position and negate the partner field entry when negating the player field entry. In a full game f=0. Read undirected pairs just once.

Here is the entire finite proof obligation. It is verified in table629, decode629 and check_powers in the same file.

1. Check exactly the stated word set and the entry ranges. Partners are reciprocal within each game, self-indices allowed only for f=1. Each game has ten distinct field entries and is a matching of five pairs. Half games are preserved as matchings by negation of field entries.
2. Apply the two weighted tests for points and ordered pairs in “Why quadratic signs suffice” above. Here e of the entry is a modulo two. For different positions in a game with exponents a and b, the difference sign is min(a,b) modulo two plus the bit at 2|a-b|-1 if the signs agree or 2|a-b| if they disagree, all modulo two. When a=b use a modulo two plus bit zero. These formulas follow by factoring out the lower power and using e(-1)=0. The tests give weight two on every point and partner key, sixteen on every opponent key, for all 512 lines. No separate balance of the opposite pairs is required because bit zero is included in M.

Thus for the actual field the row works by developing and translating as before, using (q-1)/2 powers in each half and q-1 in the full game. Fill each hole with the eleven-player cyclic schedule using pairs {r+i,r-i} modulo 11 for i=1 through 5. The midpoint gives the one partnership. Test with `python -I -S verify.py --frames`. The optional functions powers_prime and full10 implement the expansion for prime q. The sign proof itself includes nonprime fields.

## Unequal frames for 581, 591 and 1121 players

Three explicit finite unequal `(2,10)` whist frames settle the cases $n\in\{58,59,112\}$ ($v\in\{581,591,1121\}$). Each has one extra group $W$ alongside equal ordinary groups, and is checked directly against Definition 2.4 by `check_unequal_frame` when `verify.py --frames` is run, as well as filled to a simple `GWhD(v)`.

### Types $50^{11}30^1$ (581 players) and $50^{11}40^1$ (591 players)

Take 550 ordinary players labelled $275c+55x+11y+u$ for $(c,x,y,u)\in\mathbb Z_2\times\mathbb Z_5\times\mathbb Z_5\times\mathbb Z_{11}$ with coordinatewise addition, partitioned into eleven groups of 50 by $u$. Take a twelfth group $W=\{550,\ldots,550+w-1\}$ of size $w=30$ (for 581) or $w=40$ (for 591), and a shared extra player $550+w$.

* **Translates missing ordinary groups.** Read adjacent pairs in `starter581` (53 rows) or `starter591` (54 rows) from `seeds.json`. Developing by all 550 translations of $\mathbb Z_2\times\mathbb Z_5\times\mathbb Z_5\times\mathbb Z_{11}$ while fixing $W$ yields 50 partial rounds missing each ordinary group $u$. In the starter every ordinary player outside group $u=0$ and every member of $W$ appears once, ordinary $u$-values within each game are distinct, and at most one member of $W$ occurs per game.
* **Partial rounds missing $W$.** For 581 take $(k,\text{tail})\in\{(0,(7,8,9)),(1,(7,9,8)),(4,(8,7,9))\}$ in order (30 rounds); for 591 take $(k,\text{tail})\in\{(1,(7,8,9)),(2,(7,9,8)),(3,(8,7,9)),(4,(9,8,7))\}$ in order (40 rounds). For each $(k,\text{tail})$ put $f=(0,1,2,3,4,5,6)+\text{tail}$, and for each $a\in\{1,\ldots,10\}$ form one partial round of 55 games indexed by $y\in\mathbb Z_5$ and $t\in\mathbb Z_{11}$, pairing $(0,x,y,(af[x]+t)\bmod 11)$ with $(1,x,(y+k)\bmod 5,(af[5+x]+t)\bmod 11)$ for $x\in\mathbb Z_5$. For any unordered ordinary cross-group difference $(c,x,y,u)$ up to sign, the extra rounds contribute $M=(w/10)[c=0,y=0,x\ne 0]+[c=1,y\in K]$ meetings and $P=[c=1,x=0,y\in K]$ partnerships (where $K=\{0,1,4\}$ for 581 and $K=\{1,2,3,4\}$ for 591), and the starter supplies exactly $9-M$ meetings and $1-P$ partnerships on all 250 unordered keys.
* **Fillings.** Identify ordinary group $u$ with $0,\ldots,49$ via $25c+5x+y$ (and the shared player with 50) and fill translate $(c,x,y,u)$ with local round $25c+5x+y$ of the 51-player Example 1.8 filler. Identify $W$ with $0,\ldots,w-1$ (and the shared player with $w$) and fill the $i$-th partial round missing $W$ with local round $i$ of the cyclic prime filler of order $w+1$ (31 or 41). Unite local round 50 of the eleven ordinary groups with local round $w$ of $W$ for the final round resting $550+w$. This yields 581 rounds (33,698 distinct games) and 591 rounds (34,869 distinct games).

### Type $10^{101}110^1$ (1121 players)

Take 1,010 ordinary players labelled $505c+101x+u$ for $(c,x,u)\in\mathbb Z_2\times\mathbb Z_5\times\mathbb Z_{101}$ with coordinatewise addition, partitioned into 101 groups of 10 by $u$, a 102nd group $W=\{1010,\ldots,1119\}$ of size 110, and a shared extra player 1120.

* **Translates missing ordinary groups.** Read adjacent pairs in `starter1121` (111 rows) from `seeds.json` and develop by all 1,010 translations of $\mathbb Z_2\times\mathbb Z_5\times\mathbb Z_{101}$, fixing $W$, giving 10 partial rounds missing each ordinary group $u$.
* **Partial rounds missing $W$.** For each tuple $(a,b,n,h)$ in $(1,4,25,1)$, $(2,86,25,1)$, $(10,91,5,0)$, each $c\in\{0,1\}$ and each $j\in\{0,\ldots,n-1\}$ (110 rounds in order), put $z=2^{(100/n)j}\bmod 101$, and for each $t\in\mathbb Z_{101}$ form one game of five teams pairing $(c,x,(t+za\cdot 95^x)\bmod 101)$ with $(1-c,(x+h)\bmod 5,(t+zb\cdot 95^{(x+h)\bmod 5})\bmod 101)$ for $x\in\mathbb Z_5$. Together with the starter translates, every inter-group pair meets once as partners and eight times as opponents, with zero intra-group meetings.
* **Fillings.** Fill each ordinary group $u$ (identifying $(c,x,u)$ with $5c+x$ and 1120 with 10) using the cyclic 11-player filler. Fill $W$ (local labels $0,\ldots,109$ and shared point 110) with the self-contained simple 111-player design `filler111`: partition $0,\ldots,109$ into eleven small groups $G_s=\{11a+s:0\le a<10\}$ ($s\in\mathbb Z_{11}$), let the internal game of index $r$ in $G_s$ map the 11-player round $r$ via $a\mapsto 11a+s$ ($a<10$) and $10\mapsto 110$; for $r=0,\ldots,8$ and $s\in\mathbb Z_{11}$, round $11r+s$ takes that internal game plus ten cross-group games ($z=1,\ldots,10$) using the 1-factorization teams $\{9,r\}$ and $\{(r+k)\bmod 9,(r-k)\bmod 9\}$ ($1\le k\le 4$) placed at $11a+((s+z(1+p_r(a)))\bmod 11)$ where $p_r$ swaps $0$ and $r$; round $99+s$ takes internal game $r=9$ in $G_s$ plus one horizontal game per $a$ pairing $11a+((s\pm k)\bmod 11)$ ($1\le k\le 5$); round 110 takes internal game $r=10$ in all eleven small groups. Combining local rounds $0,\ldots,109$ with the 110 partial rounds missing $W$ and uniting the final filler rounds produces 1,121 rounds with 125,552 distinct ten-player sets.

