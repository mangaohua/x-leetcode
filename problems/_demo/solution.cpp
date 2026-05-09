#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    while (cin >> n) {
        vector<int> a(n);
        for (int &x : a) cin >> x;
        int l = 0, r = n - 1, ans = 0;
        while (l < r) {
            ans = max(ans, min(a[l], a[r]) * (r - l));
            if (a[l] < a[r]) ++l;
            else --r;
        }
        cout << ans << '\n';
    }
}
