// Finite, user-started playback that pauses on hidden tabs. Under reduced motion the page hides Play
// and keeps direct stepping, so nothing moves on its own.
export const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

export type PlayState = "idle" | "playing" | "paused" | "done";

export class Playback {
  private timer: number | undefined;
  private step = -1;
  constructor(private steps: number, private intervalMs: number, private onStep: (i: number) => void, private onState: (s: PlayState, step: number) => void) {
    document.addEventListener("visibilitychange", () => { if (document.hidden) this.pause(); });
  }
  get current(): number { return this.step; }
  play(): void {
    if (this.timer !== undefined) return;
    if (this.step >= this.steps - 1 || this.step < 0) this.jump(0);
    this.onState("playing", this.step);
    this.timer = window.setInterval(() => {
      if (this.step >= this.steps - 1) { this.stop("done"); return; }
      this.jump(this.step + 1);
    }, this.intervalMs);
  }
  pause(): void { if (this.timer !== undefined) this.stop("paused"); }
  reset(): void { this.halt(); this.step = -1; this.onStep(-1); this.onState("idle", -1); }
  next(): void { this.halt(); this.jump(Math.min(this.step + 1, this.steps - 1)); this.onState(this.step >= this.steps - 1 ? "done" : "paused", this.step); }
  prev(): void { this.halt(); this.jump(Math.max(this.step - 1, 0)); this.onState("paused", this.step); }
  jump(i: number): void { this.step = Math.max(0, Math.min(i, this.steps - 1)); this.onStep(this.step); }
  private halt(): void { if (this.timer !== undefined) { window.clearInterval(this.timer); this.timer = undefined; } }
  private stop(state: "paused" | "done"): void { this.halt(); this.onState(state, this.step); }
}
