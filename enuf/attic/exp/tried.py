# Options explored while designing ENUF, then dropped. One line each:
#   step | tasks (C,R,O) | option | verdict | what happened | when
# verdict: - scored worse;  = no clear gain;  + helped, but too big,
# slow or long to keep. Results come from the version of the time (old = the
# forest-based EZR2 of the notbad paper; 27Dec = bin-based planner; 29Dec =
# today's tree and points), so compare within a line, not between lines.
# Usage: python3 tried.py    (prints counts; writes tried.tsv)
T = """
bin|CRO|2 bins|-|loses 2 to 8 points|29Dec
bin|CRO|3 bins|-|loses up to 1.6 points|29Dec
bin|CRO|5 bins|=|within 1 point of 7|29Dec
bin|CRO|16 bins|=|within 1 point of 7|29Dec
bin|CRO|32 bins|=|no better; plans 2 points worse (not significant)|29Dec
bin|C|64 bins|=|no better than 16, slower|old
bin|C|256 bins|=|no better than 16, slower|old
bin|CR|equal-width bins|-|-17.5 AUC on hypothyroid; regression error .51 not .44|old
bin|C|recursive (MDL) bins|-|-1.5 AUC; -4.1 for naive Bayes|old
bin|C|merge bins by entropy|=|no gain|old
bin|C|new bins at each tree node|=|88.6 vs 88.8 accuracy, 78% slower|old
bin|R|every value is a cut|=|error .072 vs .073|old
bin|C|pool rare symbols (at most 15)|+|faster on ID-like columns, but more code|old
learn|CR|forest of 30 trees|+|82 AUC vs 72 for one tree; one tree has 1.19 times the error|old
learn|C|60 or more trees|+|+0.5 AUC for twice the time|old
learn|C|boosting (SAMME)|-|82.5 vs 83.6 accuracy for the plain forest|old
learn|CR|fast-and-frugal tree|-|78.9 vs 79.5; error .42 vs .20|old
learn|R|deeper fast-and-frugal trees|=|flat past depth 7|old
learn|R|best of 16 fast-and-frugal trees|-|error .624 vs .572|old
learn|C|bagged naive Bayes|=|no change|old
learn|C|random-subspace naive Bayes|=|no change|old
learn|C|AODE|=|no gain|old
learn|C|naive Bayes per cluster|=|no gain|old
learn|C|k nearest neighbors, classifying|=|12 times slower, no better|old
learn|C|FastMap splits, classifying|=|80.79 vs 80.77 AUC|old
learn|R|FastMap splits, regressing|-|gain 46.88 vs 47.86, 4.5 times slower|old
learn|C|beam search for rules|=|did not help|26Dec
learn|C|pairs of bins, classifying|+|+2.4 AUC (86 wins, 10 losses), but slow (up to 15 seconds) and long|26Dec
learn|R|pairs of bins, regressing|-|loses 18.9 points, on 76 of 94 sets|26Dec
learn|C|cluster rows, then learn rules, classifying|-|loses .2 to 6.1 AUC|26Dec
learn|R|cluster rows by distance, regressing|=|43.4 vs 42.8 for no clusters|26Dec
learn|R|one small rule set per group of rows|=|52 vs 54.5 for one tree, on 94 sets (separate runs)|26Dec
learn|C|ripple-down rules, one leaf answers|-|67 to 74 AUC vs 80.9 for a forest|17Dec
learn|C|ripple-down rules, all leaves vote|-|78.4 vs 80.9 AUC for a forest|17Dec
learn|C|ripple-down examples, no tree|-|79.1 vs 80.9 AUC for a forest|17Dec
learn|R|linear regression|-|29 vs 36 for points in bins|25Dec
learn|R|ridge regression|-|33 vs 36 for points in bins|25Dec
learn|R|k nearest neighbors, regressing|-|24 (k=1) and 34 (k=5) vs 36 for points in bins|25Dec
learn|R|CART, depth 3|-|32 vs 36 for points in bins|25Dec
learn|R|boost rules on their residuals|=|+0.8 points|25Dec
learn|R|only 1 or 2 bins per column get points|-|25 and 29 vs 34 for every bin|25Dec
learn|R|medians, interpolated between bins|+|29 to 36 points for additive rules, but a tree needs neither|25Dec
learn|O|distance to the centers of best and rest|-|win 80 vs 89 for 3 nearest labels (when picking existing rows)|27Nov
learn|C|learn from a forest's votes|=|did not help|26Dec
learn|R|rules for bands of y|-|38 vs 52 for groups split on x|26Dec
learn|R|tree plus points|+|+0.7 points for a second learner|29Dec
learn|C|points plus tree|+|+0.7 points for a second learner|29Dec
learn|R|points, no tree|-|loses 18 to 50 points|29Dec
learn|C|tree, no points|-|loses 2.4 to 2.8 points|29Dec
learn|CR|points, 50 passes not 5|-|regression 55 vs 83 (SE); classification 75 vs 78|29Dec
learn|CR|no doubt|-|loses 4.8 on non-SE regression; else under 1|29Dec
learn|O|active learning picks the labels|=|gain .47 vs .47 for random labels|old
learn|O|45 labels, not 50|=|52.1 vs 52.5|29Dec
learn|O|best rows only, no contrast|-|gain .36 vs .47|old
learn|O|best rows vs mean of rest|-|gain .37 vs .47|old
learn|O|best vs rest bins, one way|-|gain .38 vs .43 (19 wins, 41 losses)|27Dec
learn|O|best vs rest bins, two way|=|gain .42 vs .43|27Dec
learn|O|bins scored by mean distance to ideal|=|win .52 vs .528 for the tree, on the same 60 sets (separate runs)|27Dec
weigh|C|weigh columns by mutual information|=|80.95 vs 80.77 AUC|old
weigh|C|weigh columns by information gain|-|-4 to -6 AUC|old
weigh|O|rank changes by gain per unit of change|-|gain .415 vs .435|10Dec
weigh|O|walk to nearest better leaf (XTREE)|-|gain .28 vs .47|old
weigh|O|walk to best leaf, then fill|=|50.6 vs 52.8, and one more rule|29Dec
weigh|O|move to the bin's mean|=|gain .449 vs .435|10Dec
weigh|O|move to the bin's nearest edge|=|gain .431 vs .435|10Dec
weigh|O|move to the best leaf's mean|+|+0.5 to 0.7, but asks for impossible values|29Dec
weigh|O|move to the best leaf's median|-|loses 5 points (p=.06)|29Dec
weigh|O|move to the least value of the bin|-|loses 7 points|29Dec
weigh|O|snap to values in the best leaf only|=|49.9 vs 51.3 (p=.19)|29Dec
weigh|O|leave rows already in the best leaf|-|loses 1.2 (4 wins, 26 losses)|29Dec
top|CRO|top 1|-|loses 5 to 36 points|29Dec
top|CR|top 3|-|loses 1.7 to 2.9 points|29Dec
top|CRO|top 5|-|loses 8.1 on non-SE plans; else under 1|29Dec
top|CRO|top 7|-|loses 3 on non-SE plans; else under 1|29Dec
top|CRO|top 10|=|within 1 point|29Dec
top|CRO|top sqrt(x)|-|loses 6 on plans|29Dec
top|CRO|use all effects|+|under 1 point, but 2.8 on non-SE plans (14 changes, not 8)|29Dec
top|R|effects over 20% of the largest, regressing|-|loses 4 to 22 points|29Dec
top|C|effects over 20% of the largest, classifying|=|same score, but 13 to 20 effects to read|29Dec
top|O|effects over 20% of the largest, planning|-|45.9 vs 50.4 for top 5|29Dec
top|O|top 4 bins|-|gain .43 vs .52 for bins over 10% of the largest|27Dec
apply|C|Laplace-smoothed votes|=|no gain|old
apply|R|y of the nearest row in the leaf|+|error .52 vs .63, but only inside a forest|old
apply|R|distance-weighted mean of the leaf|-|error .578 vs .521|old
apply|O|simulated annealing|-|gain .35 vs .47|old
apply|O|NSGA-III|-|gain .31 vs .47|old
apply|O|DiCE|-|gain .24 vs .47|old
apply|O|REVISE|-|gain .08 vs .47|old
apply|O|reinforcement learning (CFRL)|-|gain .30 vs .47; worse still with 1,000 labels|old
apply|O|clip to the range of the best rows (Alves)|=|gain .45 vs .47|old
apply|O|TabICL picks among 8 moves|=|same rank, over 100 times slower|29Dec
apply|O|LightGBM picks among 8 moves|=|same rank, and a large library|29Dec
"""
import collections, os
R = [l.split("|") for l in T.strip().split("\n")]
assert all(len(r) == 6 and r[3] in "-=+" and set(r[1]) <= set("CRO") for r in R)
assert len({r[2] for r in R}) == len(R)
if __name__ == "__main__":
  C = collections.Counter
  print(len(R), "dropped;", dict(C(r[3] for r in R)), dict(C(r[0] for r in R)),
        dict(C(c for r in R for c in r[1])))
  with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tried.tsv"), "w") as f:
    f.write("step\ttasks\toption\tverdict\tresult\twhen\n")
    for r in R: f.write("\t".join(r) + "\n")
