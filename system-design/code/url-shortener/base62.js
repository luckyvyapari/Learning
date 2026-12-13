const ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";

function encode(n) {
  n = BigInt(n);
  if (n === 0n) return ALPHABET[0];
  let out = "";
  while (n > 0n) {
    out = ALPHABET[Number(n % 62n)] + out;
    n /= 62n;
  }
  return out;
}

function decode(s) {
  let n = 0n;
  for (const ch of s) n = n * 62n + BigInt(ALPHABET.indexOf(ch));
  return n;
}

module.exports = { encode, decode };

if (require.main === module) {
  console.log(encode(125938), decode(encode(125938)));
  console.log("62^7 =", 62n ** 7n);
  console.log("start counter at 62^5 -> 6 chars:", encode(62n ** 5n));
}
