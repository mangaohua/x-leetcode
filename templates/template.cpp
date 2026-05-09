#include <algorithm>
#include <cstdio>
#include <cstdint>
#include <vector>
using namespace std;

struct FastInput {
    static constexpr int SZ = 1 << 20;
    int idx = 0, size = 0;
    char buf[SZ];

    inline char read() {
        if (idx >= size) {
            size = (int)fread(buf, 1, SZ, stdin);
            idx = 0;
            if (size == 0) return 0;
        }
        return buf[idx++];
    }

    template <class T>
    bool nextInt(T &out) {
        char c = read();
        T sign = 1, x = 0;
        while (c && (c < '0' || c > '9') && c != '-') c = read();
        if (!c) return false;
        if (c == '-') {
            sign = -1;
            c = read();
        }
        while (c >= '0' && c <= '9') {
            x = x * 10 + (c - '0');
            c = read();
        }
        out = x * sign;
        return true;
    }
};

int main() {
    FastInput in;
    int n;
    while (in.nextInt(n)) {
        // TODO: parse one case and print one answer.
        printf("%d\n", n);
    }
    return 0;
}
