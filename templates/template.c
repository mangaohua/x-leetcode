#include <stdio.h>
#include <stdlib.h>

static inline int read_int(int *out) {
    int c = getchar_unlocked();
    int sign = 1;
    int x = 0;
    while (c != EOF && (c < '0' || c > '9') && c != '-') c = getchar_unlocked();
    if (c == EOF) return 0;
    if (c == '-') {
        sign = -1;
        c = getchar_unlocked();
    }
    while (c >= '0' && c <= '9') {
        x = x * 10 + (c - '0');
        c = getchar_unlocked();
    }
    *out = x * sign;
    return 1;
}

int main(void) {
    int n;
    while (read_int(&n)) {
        /* TODO: parse one case and print one answer. */
        printf("%d\n", n);
    }
    return 0;
}

