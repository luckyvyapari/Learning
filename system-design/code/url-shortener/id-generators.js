// 1) Range allocation: each server leases a block of IDs from a coordinator
//    (a DB row updated atomically, or ZooKeeper) and hands them out locally.
class RangeAllocator {
  constructor(fetchNextRange, blockSize = 1_000_000) {
    this.fetchNextRange = fetchNextRange; // async () => startOfNewBlock (atomic on the coordinator)
    this.blockSize = blockSize;
    this.next = 0n;
    this.end = 0n;
  }
  async nextId() {
    if (this.next >= this.end) {
      const start = BigInt(await this.fetchNextRange(this.blockSize));
      this.next = start;
      this.end = start + BigInt(this.blockSize);
    }
    return this.next++;
  }
}

// 2) Snowflake-style: 41-bit timestamp | 10-bit machine id | 12-bit sequence
class Snowflake {
  constructor(machineId, epoch = 1700000000000n) {
    if (machineId < 0 || machineId > 1023) throw new Error("machineId 0..1023");
    this.machineId = BigInt(machineId);
    this.epoch = epoch;
    this.lastMs = -1n;
    this.seq = 0n;
  }
  nextId() {
    let now = BigInt(Date.now()) - this.epoch;
    if (now === this.lastMs) {
      this.seq = (this.seq + 1n) & 0xFFFn;
      if (this.seq === 0n) { while (now <= this.lastMs) now = BigInt(Date.now()) - this.epoch; } // 4096/ms used up
    } else {
      this.seq = 0n;
    }
    this.lastMs = now;
    return (now << 22n) | (this.machineId << 12n) | this.seq;
  }
}

// 3) Make sequential IDs non-guessable: bijective scramble (reversible, no collisions).
//    XOR with a secret, then multiply by an odd constant mod 2^k.
function scramble(id, secret = 0x5DEECE66Dn, bits = 41n) {
  const mask = (1n << bits) - 1n;
  return ((BigInt(id) ^ secret) * 0x9E3779B1n) & mask; // odd multiplier => bijection on [0, 2^bits)
}

module.exports = { RangeAllocator, Snowflake, scramble };

if (require.main === module) {
  const sf = new Snowflake(7);
  const ids = new Set();
  for (let i = 0; i < 10000; i++) ids.add(sf.nextId());
  console.log("snowflake unique:", ids.size === 10000);
  const seen = new Set();
  for (let i = 0n; i < 100000n; i++) seen.add(scramble(i));
  console.log("scramble collision-free:", seen.size === 100000);
}
