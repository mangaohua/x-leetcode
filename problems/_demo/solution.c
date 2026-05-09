#include <stdio.h>

int main(void) {
    int n;
    while (scanf("%d", &n) == 1) {
        int a[1024];
        for (int i = 0; i < n; ++i) scanf("%d", &a[i]);
        int l = 0, r = n - 1, ans = 0;
        while (l < r) {
            int h = a[l] < a[r] ? a[l] : a[r];
            int area = h * (r - l);
            if (area > ans) ans = area;
            if (a[l] < a[r]) ++l; else --r;
        }
        printf("%d\n", ans);
    }
    return 0;
}

