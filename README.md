# 0/1 Knapsack Blitz solver

Exact Python 3 solver for batches of 0/1 knapsack instances.
Reads T, then per case N W followed by N weight/value lines from stdin,
prints the maximum total value per case.

Strategy is chosen per instance: meet-in-the-middle for small N,
DP by capacity or by value when either is cheap, and density-ordered
branch-and-bound with a fractional-knapsack bound otherwise.
