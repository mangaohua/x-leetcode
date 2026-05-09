const fs = require("fs");

const data = fs.readFileSync(0, "utf8").trim().split(/\s+/).map(Number);
const out = [];
let i = 0;

while (i < data.length) {
  const n = data[i++];
  // TODO: parse one case and append one answer.
  out.push(String(n));
}

process.stdout.write(out.join("\n"));

