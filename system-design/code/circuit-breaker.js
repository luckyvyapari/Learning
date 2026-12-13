class CircuitBreaker {
  constructor(fn, { failureThreshold = 5, resetTimeoutMs = 30000, timeoutMs = 1000 } = {}) {
    this.fn = fn;
    this.failureThreshold = failureThreshold;
    this.resetTimeoutMs = resetTimeoutMs;
    this.timeoutMs = timeoutMs;
    this.state = "CLOSED";
    this.failures = 0;
    this.openedAt = 0;
  }

  async call(...args) {
    if (this.state === "OPEN") {
      if (Date.now() - this.openedAt < this.resetTimeoutMs) {
        throw new Error("CIRCUIT_OPEN");
      }
      this.state = "HALF_OPEN";
    }
    try {
      const result = await Promise.race([
        this.fn(...args),
        new Promise((_, rej) => setTimeout(() => rej(new Error("TIMEOUT")), this.timeoutMs)),
      ]);
      this.#onSuccess();
      return result;
    } catch (err) {
      this.#onFailure();
      throw err;
    }
  }

  #onSuccess() {
    this.failures = 0;
    this.state = "CLOSED";
  }

  #onFailure() {
    this.failures++;
    if (this.state === "HALF_OPEN" || this.failures >= this.failureThreshold) {
      this.state = "OPEN";
      this.openedAt = Date.now();
    }
  }
}
module.exports = CircuitBreaker;

if (require.main === module) {
  let down = true;
  const flaky = async () => { if (down) throw new Error("boom"); return "ok"; };
  const cb = new CircuitBreaker(flaky, { failureThreshold: 3, resetTimeoutMs: 200 });
  (async () => {
    for (let i = 1; i <= 5; i++) {
      try { await cb.call(); } catch (e) { console.log(i, e.message, cb.state); }
    }
    await new Promise(r => setTimeout(r, 250));
    down = false;
    console.log("after wait:", await cb.call(), cb.state);
  })();
}
