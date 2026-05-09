import java.io.*;
import java.util.*;

public class Main {
    static final class FastScanner {
        private final InputStream in = System.in;
        private final byte[] buffer = new byte[1 << 16];
        private int ptr = 0, len = 0;

        private int read() throws IOException {
            if (ptr >= len) {
                len = in.read(buffer);
                ptr = 0;
                if (len <= 0) return -1;
            }
            return buffer[ptr++];
        }

        Integer nextInt() throws IOException {
            int c, sign = 1, x = 0;
            do {
                c = read();
                if (c == -1) return null;
            } while ((c < '0' || c > '9') && c != '-');
            if (c == '-') {
                sign = -1;
                c = read();
            }
            while (c >= '0' && c <= '9') {
                x = x * 10 + c - '0';
                c = read();
            }
            return x * sign;
        }
    }

    public static void main(String[] args) throws Exception {
        FastScanner fs = new FastScanner();
        StringBuilder out = new StringBuilder();
        Integer n;
        while ((n = fs.nextInt()) != null) {
            // TODO: parse one case and append one answer.
            out.append(n).append('\n');
        }
        System.out.print(out);
    }
}

