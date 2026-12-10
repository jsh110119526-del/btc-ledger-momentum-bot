"""RAY variant: buy 100% RAY (highest-volatility asset) on its first line, hold to end. Deterministic."""

import json, sys
ASSETS=("ETH","SOL","RAY")
class Bot:
    def __init__(self):
        self.step_of={}; self.closes={a:{} for a in ASSETS}; self.bought=False; self.want=None
    def decide(self,line):
        try: c=json.loads(line)
        except Exception: return {"action":"hold"}
        a,t=c.get("asset"),c.get("t")
        if a not in ASSETS or type(t) is not int: return {"action":"hold"}
        try: close=int(c["close"])
        except Exception: return {"action":"hold"}
        if t not in self.step_of: self.step_of[t]=len(self.step_of)
        step=self.step_of[t]; self.closes[a][step]=close
        
        if a=="RAY" and not self.bought:
            self.bought=True; return {"action":"buy","pct":100}
        return {"action":"hold"}
def main():
    b=Bot()
    for raw in sys.stdin.buffer:
        out=b.decide(raw.decode("utf-8",errors="replace"))
        sys.stdout.write(json.dumps(out,separators=(",",":"))+"\n"); sys.stdout.flush()
main()
