# Games of ten in pairs with one player resting

We give explicit simple **(2,10) generalized whist tournament designs** for all 42 possible exceptions in [Abel, Costa, Finizio and Greig, JCMCC 61 (2007), 3–19, Theorem 4.5](https://combinatorialpress.com/article/jcmcc/Volume%20061/vol-061-paper%201.pdf#page=15). We also give [families of whist frames over finite fields](FRAMES.md). The reference list is the one printed in 2007. We make no claim of priority.

For $v=10n+1$ players, a schedule has $v$ rounds. Each player rests once. Each round divides the other players into $n$ games of five teams of two. Each pair of players are partners once and opponents eight times (Definition 1.1, $a=1$). Here **simple** means that no ten-player set occurs twice, even with different partners.

## Reproduce the results

Use Python 3.10 or newer with the standard library. Run these commands from this directory.

```sh
python -I -S verify.py --frames
python -I -S verify.py 161 391 --export schedules
```

The first command checks every listed order, the frame ingredients (uniform and unequal), the finite calculations used in the proofs, and negative controls. Without `--frames` the program checks just the requested schedules, defaulting to all. Use **numbers of players** as arguments. Export requires a new directory. For example, `schedules/161.json` contains rounds, then games, then pairs of zero-based player numbers. Player $i$ rests in round $i$. For 2051 there are two files, `2051.json` and `2051-td.json`.

The verifier streams each schedule, checks every round as a partition, counts partnerships and oppositions separately for every unordered pair and stores the sorted player sets to detect repeats. Inspect `check` for the entire definition test. The extra frame test uses contiguous holes of size $h$ for uniform frames (`check`) and arbitrary group partitions for the three unequal frames (`check_unequal_frame`), demanding zero meetings within any group. The full-round test uses no holes and $v-1$ rounds. No search programs or remote services are required.

## Certificates

| $n$ | Players | Construction | Distinct games |
|---:|---:|---|---:|
| 14 | 141 | Translations on $\mathbb Z_3\times\mathbb Z_{47}$ | 1,974 |
| 16 | 161 | One fixed player | 2,576 |
| 17 | 171 | Translations on $\mathbb Z_{9}\times\mathbb Z_{19}$ | 2,907 |
| 20 | 201 | Translations on $\mathbb Z_{3}\times\mathbb Z_{67}$ | 4,020 |
| 22 | 221 | Translations on $\mathbb Z_{13}\times\mathbb Z_{17}$ | 4,862 |
| 23 | 231 | Translations on $\mathbb Z_{3}\times\mathbb Z_{77}$ | 5,313 |
| 26 | 261 | Translations on $\mathbb Z_3^2\times\mathbb Z_{29}$ | 6,786 |
| 30 | 301 | Translations on $\mathbb Z_{7}\times\mathbb Z_{43}$ | 9,030 |
| 35 | 351 | Translations on $\mathbb Z_3^3\times\mathbb Z_{13}$ | 12,285 |
| 38 | 381 | Translations on $\mathbb Z_{3}\times\mathbb Z_{127}$ | 14,478 |
| 39 | 391 | Frame $30^{13}$ | 15,249 |
| 47 | 471 | Translations on $\mathbb Z_{3}\times\mathbb Z_{157}$ | 22,137 |
| 50 | 501 | One fixed player, translations on $\mathbb Z_4\times\mathbb Z_5^3$ | 25,050 |
| 51 | 511 | Translations on $\mathbb Z_{7}\times\mathbb Z_{73}$ | 26,061 |
| 58 | 581 | Unequal frame $50^{11}30^1$ | 33,698 |
| 59 | 591 | Unequal frame $50^{11}40^1$ | 34,869 |
| 68 | 681 | Frame $40^{17}$ | 46,308 |
| 73 | 731 | Frame $10^{73}$ | 53,363 |
| 79 | 791 | Frame $10^{79}$ | 62,489 |
| 80 | 801 | Translations on $\mathbb Z_3^2\times\mathbb Z_{89}$ | 64,080 |
| 83 | 831 | Translations on $\mathbb Z_{3}\times\mathbb Z_{277}$ | 68,973 |
| 90 | 901 | Translations on $\mathbb Z_{901}$ (Z-cyclic) | 81,090 |
| 92 | 921 | Frame $40^{23}$ | 84,732 |
| 93 | 931 | Frame $30^{31}$ | 86,583 |
| 95 | 951 | Frame $50^{19}$ | 90,345 |
| 98 | 981 | Translations on $\mathbb Z_{9}\times\mathbb Z_{109}$ | 96,138 |
| 112 | 1121 | Unequal frame $10^{101}110^1$ | 125,552 |
| 113 | 1131 | Frame $10^{113}$ | 127,803 |
| 114 | 1141 | Frame $60^{19}$ | 130,074 |
| 116 | 1161 | Frame $40^{29}$ | 134,676 |
| 119 | 1191 | Frame $70^{17}$ | 141,729 |
| 170 | 1701 | Frame $100^{17}$ | 289,170 |
| 171 | 1711 | Frame $90^{19}$ | 292,581 |
| 173 | 1731 | Frame $10^{173}$ | 299,463 |
| 175 | 1751 | Frame $70^{25}$ | 306,425 |
| 176 | 1761 | Truncated transversal design | 309,936 |
| 177 | 1771 | Frame $30^{59}$ | 313,467 |
| 178 | 1781 | Truncated transversal design | 317,018 |
| 179 | 1791 | Truncated transversal design | 320,589 |
| 205 | 2051 | Frame $50^{41}$ and a truncated transversal design | 420,455 |
| 207 | 2071 | Truncated transversal design | 428,697 |
| 268 | 2681 | Frame $40^{67}$ | 718,508 |

Each row is one case, covering all 42 possible exceptions on the 2007 printed list (the impossible case $n=2$ is separate). Both constructions of the 2051-player schedule have the indicated game count, giving 43 schedules and 6,051,994 distinct games in total.

### Direct schedules

In `seeds.json`, each `direct` entry consists of $a,b$ and an initial round. A row of ten numbers is a game, with adjacent entries paired. Decode $bi+j$ as $(i,j)$ in $\mathbb Z_a\times\mathbb Z_b$. Add every group element to the initial round. It misses zero, so every player rests once. The program checks the resulting schedule in full.

For **261**, read adjacent pairs in `starter261`. Write each label as $87a+29b+c$ with $0\le a,b<3$ and $0\le c<29$. Add the three coordinates of the round number independently modulo $3,3,29$. Each nonzero point occurs once initially, and each nonzero directed difference occurs once among partners and eight times among opponents. Each such occurrence translates once to any specified ordered pair with that difference.

For **801**, use `starter801` and the rule for 261 with $267a+89b+c$, $0\le c<89$, and moduli $3,3,89$. The same difference counts hold.

For **351**, use `starter351` in the same file, again pairing adjacent entries. Write each label as $117a+39b+13c+y$ with $0\le a,b,c<3$ and $0\le y<13$. Add the four coordinates of the round number independently modulo $3,3,3,13$. The translation group is noncyclic of exponent 39. The initial round covers every nonzero point once. For each nonzero difference it contains one ordered partnership and eight ordered oppositions. Translation takes each occurrence to a given ordered pair with that difference exactly once. The program also checks all 12,285 player sets for repetition.

The construction for **161** fixes one extra player, labelled 160. Translate the paired games in `cert161.json` by each element of $\mathbb Z_{160}$. Round 160 consists of the sixteen residue classes modulo 16, partnering each player with the player 80 steps away. In the initial round, finite ordered partner differences occur once each except for 0 and 80, which are absent. Nonzero opponent differences occur eight times each except for multiples of 16 other than 80, which occur seven times each. These counts in `rotational` suffice because a given ordered pair with the specified difference receives exactly one translate of each occurrence. The last round supplies exactly the missing meetings. The fixed player's partner and eight opponents each run through every finite player under translation.

The construction for **501** also fixes one extra player, labelled 500. Read adjacent pairs in `starter501`. Write every other label as $125c+25x+5y+z$ with $0\le c<4$ and $0\le x,y,z<5$, and add the four coordinates of the round number independently modulo $4,5,5,5$, keeping 500 fixed. This gives rounds 0 to 499. Round 500 consists of the fifty cosets of the subgroup $H$ of the ten elements $(c,x,0,0)$ with $c$ even, partnering each player with its translate by $(2,0,0,0)$, which is label 250. In the initial round every nonzero point occurs once. Finite ordered partner differences occur once each except for 0 and 250, which are absent. Nonzero opponent differences occur eight times each except for the eight elements of $H$ other than 0 and 250, which occur seven times each. The last round supplies exactly the missing meetings, and the fixed player's partner and eight opponents again run through every finite player. The translation group is noncyclic. The program builds all 501 rounds from the rows by `fixed501` and checks them in full, including the 25,050 player sets for repetition.

### Combining smaller schedules

Use [Theorem 4.2, p. 16](https://combinatorialpress.com/article/jcmcc/Volume%20061/vol-061-paper%201.pdf#page=14). In 13 columns of $q$ points each, take the $q^2$ lines $x_j=aj+b$, where $a,b$ vary over the field and $j$ runs from 0 to 12. At $q=16$ the field uses binary coefficients modulo $t^4+t+1$, lowest degree in the low bit. At $q=17$ use residues. For every two columns each ordered pair appears on exactly one line. The function `td` also verifies all 78 projections.

Keep all points of the first eleven columns and the first $w_1,w_2$ points of the last two. Replace each retained point by ten players. Thus $n=11q+w_1+w_2$. The table gives the parameters.

| $q$ | $(w_1,w_2)$ | Players |
|---:|---|---:|
|16|(0,0)|1761|
|16|(1,1)|1781|
|16|(0,3)|1791|
|17|(17,1)|2051|
|17|(17,3)|2071|

On each truncated line of length $m$, place a simple whist frame of type $10^m$, one hole per point. A frame has ten partial rounds per hole, each partitioning everything except that hole. From different holes every pair are partners once and opponents eight times. Players in the same hole never meet.

* **Eleven holes.** Label a player by its hole $j$ modulo 11 and row $i$ from 0 to 9. For partial round $r=0,\ldots,8$ missing hole $j$, pair row 9 with $r$ and pair $r+k$ with $r-k$ modulo 9 for $1\le k\le4$. In game $s=1,\ldots,10$, select row $i$ in hole $j+s c_r(i)$, where $c_r$ takes the list $1,\ldots,10$ and swaps positions 0 and $r$. Each row occurs once in every other hole. At fixed $r$ any two different rows in distinct holes uniquely determine $j,s$. The row matchings cover each pair once. Partial round 9 takes one game per row with holes $j\pm k$ paired for $1\le k\le5$. These games supply exactly the same-row meetings. If two games spanning the ten rows coincide, their coefficient lists differ by affine postcomposition. Any two lists agree in at least seven positions, so the affine map fixes at least two distinct values and is the identity. Thus the lists, $j$ and $s$ coincide. This variation of Corollary 2.17 makes the frame simple.
* **Twelve holes.** Use the nonzero vectors of the affine plane of order 11, grouped by direction. For each nonzero point $p$, take every line through $p$ except the one through zero. Remove $p$, pairing $p+d$ with $p-d$. This misses precisely the hole of $p$. Two points in different holes lie on a line avoiding zero, with nine possible removed points and a unique midpoint giving partners. A game determines its line and missing point.
* **Thirteen holes.** Use Example 2.5 on p. 6. The four paired games in `frame13` are multiplied by $1,81,81^2$ modulo 130 to make one partial round. Translate by all residues. Holes are residue classes modulo 13. The program verifies the full frame and simplicity.

For each inflated player take the partial rounds indexed by that player on all lines through its point. They partition the other columns because each pair of points from distinct columns determines a unique line. Within each nonempty column adjoin a common extra player and use the corresponding 11-, 31-, 161- or 171-player schedule. Append the round resting the indexed player, then unite all rounds resting the extra player into one last round. No filler is needed for an empty column. Every pair is accounted for by exactly one line frame or one column filler. Games from distinct lines cannot coincide since lines share at most one point and each game uses ten different columns. Filler games lie within one column apart from the common extra player.

The remaining constructions, including the three unequal frames (581, 591 and 1121 players) and all infinite statements, are in [FRAMES.md](FRAMES.md).

## Credit and scope

Christopher Nelson, Multitude Observatory – Multipass AI LLC, [ORCID 0009-0008-1359-2574](https://orcid.org/0009-0008-1359-2574).

Multitude used AI systems for the mathematics, search, verification and exposition. These are reproducible integer checks and mathematical arguments. They have no external referee verdict or formal proof certificate. Simplicity is asserted for the explicit schedules in the table. The sufficient ranges in the frame proofs can be very large.
