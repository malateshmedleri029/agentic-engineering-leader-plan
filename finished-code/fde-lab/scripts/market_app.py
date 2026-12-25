from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from fde_lab.market import VENDORS, add, honest, ring, run

app = FastAPI(title="Allocation simulator")


@app.get("/run")
def simulate(rule: str = "second price", vendors: int = 5, extra: int = 0, collude: bool = False) -> dict[str, object]:
    bid = ring("Ash", "Birch") if collude else add("Ash", extra / 100) if extra else honest
    r = run(rule, bid, vendors=max(2, min(vendors, 5)))
    most = max(r.jobs.values()) / 200
    return {"cost": round(r.spent / 200), "right": r.cheapest / 2, "largest_share": round(100 * most),
            "jobs": {v: r.jobs[v] for v in VENDORS[:vendors]}, "gain": {v: r.gain[v] for v in VENDORS[:vendors]}}


PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Allocation simulator</title>
<style>body{font:17px/1.5 system-ui;max-width:860px;margin:40px auto;padding:0 20px}label{display:block;margin:14px 0}
.n{display:flex;gap:40px;flex-wrap:wrap}.n b{display:block;font-size:34px}.b{display:grid;grid-template-columns:90px 1fr 80px;gap:10px;margin:6px 0}
.b i{background:#2347d9;height:22px;border-radius:4px}</style>
<h1>Who should repair the next house?</h1>
<label>Rule <select id="rule"><option>second price</option><option>pay your bid</option></select></label>
<label>Vendors: <output id="vo">5</output> <input id="vendors" type="range" min="2" max="5" value="5"></label>
<label>Ash asks for more than its cost: <output id="eo">0</output>% <input id="extra" type="range" min="0" max="50" value="0"></label>
<label><input id="collude" type="checkbox"> Ash and Birch agree in secret</label>
<div class="n" id="n"></div><h2>What each vendor earned above its cost</h2><div id="g"></div>
<script>
const $=i=>document.getElementById(i);
async function go(){$("vo").value=$("vendors").value;$("eo").value=$("extra").value;
 const q=new URLSearchParams({rule:$("rule").value,vendors:$("vendors").value,extra:$("extra").value,collude:$("collude").checked});
 const r=await(await fetch("/run?"+q)).json(),top=Math.max(1,...Object.values(r.gain));
 $("n").innerHTML=`<p><b>$${r.cost}</b>cost of a job</p><p><b>${r.right}%</b>went to the cheapest vendor</p><p><b>${r.largest_share}%</b>went to one vendor</p>`;
 $("g").innerHTML=Object.entries(r.gain).map(([v,g])=>`<div class="b"><span>${v}</span><i style="width:${Math.max(0,100*g/top)}%"></i><span>$${g.toLocaleString()}</span></div>`).join("")}
for(const i of["rule","vendors","extra","collude"])$(i).oninput=go;go();
</script>"""


@app.get("/", response_class=HTMLResponse)
def page() -> str:
    return PAGE
