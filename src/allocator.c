/* Standalone C11 reference for the paper's three-slice experiment.
 * This program implements the optimization model without any FlexRIC APIs.
 * Example: ./allocator 60 25 15  ->  8 3 2
 */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>

enum { CAPACITY = 13, SLICES = 3 };
typedef struct { int share, demand; } Ratio;

static long long compare(Ratio x, Ratio y) {
    return (long long)x.share * y.demand - (long long)y.share * x.demand;
}

static void rank_shares(const int shares[], const int demand[], Ratio rank[]) {
    for (int i = 0; i < SLICES; ++i) {
        Ratio value = demand[i] ? (Ratio){shares[i], demand[i]} : (Ratio){1, 1};
        int j = i;
        while (j && compare(value, rank[j-1]) < 0) {
            rank[j] = rank[j-1];
            --j;
        }
        rank[j] = value;
    }
}

static int improves(const Ratio a[], const Ratio b[]) {
    for (int i = 0; i < SLICES; ++i) {
        long long delta = compare(a[i], b[i]);
        if (delta) return delta > 0;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc != SLICES + 1) {
        fputs("Usage: allocator demand0 demand2 demand5\n", stderr);
        return 2;
    }
    int d[SLICES], best[SLICES] = {0};
    long long total = 0;
    for (int i = 0; i < SLICES; ++i) {
        char *end;
        errno = 0;
        long x = strtol(argv[i+1], &end, 10);
        if (errno || end == argv[i+1] || *end || x < 0 || x > 1000000000L) {
            fputs("Expected integer demand in [0, 1000000000]\n", stderr);
            return 2;
        }
        d[i] = (int)x;
        total += x;
    }
    int budget = total < CAPACITY ? (int)total : CAPACITY;
    Ratio winner[SLICES] = {{0,1},{0,1},{0,1}};
    int found = 0;
    for (int i = 0; i <= budget && i <= d[0]; ++i) {
        for (int j = 0; j <= budget-i && j <= d[1]; ++j) {
            int s[] = {i, j, budget-i-j};
            if (s[2] > d[2]) continue;
            Ratio trial[SLICES];
            rank_shares(s, d, trial);
            if (!found || improves(trial, winner)) {
                for (int k = 0; k < SLICES; ++k) {
                    winner[k] = trial[k];
                    best[k] = s[k];
                }
                found = 1;
            }
        }
    }
    printf("%d %d %d\n", best[0], best[1], best[2]);
    return 0;
}