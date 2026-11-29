"""
knapsack.py  -  Phase 2 (part 2): Box filling with Dynamic Programming

0/1 Knapsack:
    capacity  = maximum weight the courier vehicle / box can carry
    weight    = parcel weight (integer kg)
    value     = parcel priority score (higher = more important to send now)

Goal: choose the set of parcels with the largest total priority
without exceeding the capacity. Each parcel is taken whole or not at all.

Time  : O(n * W)
Space : O(n * W)   (we keep the full table so we can backtrack and print it)
"""


def knapsack_dp(parcels, capacity):
    """
    Returns (best_value, selected_parcels, dp_table).
    dp_table[i][w] = best value using the first i parcels with capacity w.
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        wt = parcels[i - 1]["weight"]
        val = parcels[i - 1]["priority"]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                      # skip parcel i
            if wt <= w:                                  # or take parcel i
                dp[i][w] = max(dp[i][w], dp[i - 1][w - wt] + val)

    # Backtrack to find WHICH parcels were chosen
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]
    selected.reverse()

    return dp[n][capacity], selected, dp


def print_dp_table(dp, parcels, capacity, max_cols=21):
    """Prints the DP table (only the first max_cols columns if it is wide)."""
    cols = min(capacity + 1, max_cols)
    header = "Parcel".ljust(10) + "".join(f"{w:>5}" for w in range(cols))
    print(header)
    print("-" * len(header))
    for i, row in enumerate(dp):
        name = "none" if i == 0 else parcels[i - 1]["id"]
        print(name.ljust(10) + "".join(f"{v:>5}" for v in row[:cols]))
    if cols < capacity + 1:
        print(f"(showing capacities 0..{cols - 1} of {capacity})")
