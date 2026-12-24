import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, Response, jsonify, redirect, request

app = Flask(__name__)

MODEL_PATH = Path(__file__).with_name("knnregression.pkl")
with MODEL_PATH.open("rb") as f:
    model = pickle.load(f)

FEATURES = list(model.feature_names_in_)

# (min, max, whole number only) - taken from the model's training data
LIMITS = {
    "Square_Footage": (500, 5000, True),
    "Num_Bedrooms": (1, 5, True),
    "Num_Bathrooms": (1, 3, True),
    "Year_Built": (1950, 2022, True),
    "Lot_Size": (0.5, 5.0, False),
    "Garage_Size": (0, 2, True),
    "Neighborhood_Quality": (1, 10, True),
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>House price estimator</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;600&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:Figtree,sans-serif;color:#fff;
  background:linear-gradient(160deg,#1b1464 0%,#5b2a86 45%,#e0567a 80%,#ffb25b 100%) fixed}
main{max-width:1080px;margin:auto;padding:32px 18px;display:grid;gap:28px;grid-template-columns:1fr 1fr;align-items:start}
h1{font:800 clamp(2.2rem,5vw,3.6rem)/1.02 'Bricolage Grotesque',sans-serif;margin:0 0 10px}
.scene{position:sticky;top:20px}
svg{width:100%;display:block}
.price{font:800 clamp(2.4rem,6vw,3.8rem) 'Bricolage Grotesque',sans-serif;color:#ffe27a;min-height:1.3em}
.panel{background:#fffaf4;color:#23194f;border-radius:28px 28px 8px 8px;padding:26px;box-shadow:0 24px 60px #12083a66}
.row{margin-bottom:18px}
.head{display:flex;justify-content:space-between;font-weight:600;margin-bottom:6px}
.head b{color:#b8326a}
input[type=range]{width:100%;accent-color:#e0567a}
.chips{display:flex;gap:8px}
.chips button{flex:1;padding:10px;border:2px solid #d9d0f0;background:none;border-radius:10px;font:600 1rem Figtree;color:#23194f;cursor:pointer}
.chips button[aria-pressed=true]{background:#5b2a86;border-color:#5b2a86;color:#fff}
.go{width:100%;border:0;border-radius:14px;padding:16px;font:800 1.15rem 'Bricolage Grotesque',sans-serif;color:#fff;cursor:pointer;
  background:linear-gradient(90deg,#5b2a86,#e0567a,#f2843c)}
.go:hover{filter:brightness(1.1)} .go:disabled{opacity:.6;cursor:wait}
button:focus-visible,input:focus-visible{outline:3px solid #f2a33c;outline-offset:2px}
@media(max-width:760px){main{grid-template-columns:1fr}.scene{position:static}}
</style>
</head>
<body>
<div id="root"></div>
<script crossorigin src="https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js"></script>
<script crossorigin src="https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@babel/standalone@7.26.4/babel.min.js"></script>
<script type="text/babel" data-presets="react">
const { useState } = React;

const SLIDERS = [
  ["Square_Footage", "Living area", 500, 5000, 10, v => v.toLocaleString() + " sq ft"],
  ["Year_Built", "Year built", 1950, 2022, 1, v => v],
  ["Lot_Size", "Lot size", 0.5, 5, 0.1, v => v.toFixed(1) + " acres"],
  ["Neighborhood_Quality", "Neighbourhood quality", 1, 10, 1, v => v + " / 10"],
];
const CHIPS = [
  ["Num_Bedrooms", "Bedrooms", [1, 2, 3, 4, 5]],
  ["Num_Bathrooms", "Bathrooms", [1, 2, 3]],
  ["Garage_Size", "Garage (cars)", [0, 1, 2]],
];

function House({ d }) {
  const s = 0.7 + 0.3 * (d.Square_Footage - 500) / 4500;
  return (
    <svg viewBox="0 0 400 260" role="img" aria-label="Preview of your house">
      <circle cx="330" cy="50" r="28" fill="#ffe27a" />
      <ellipse cx="200" cy="245" rx="195" ry="14" fill="#2a1460" />
      <g transform={`translate(175 240) scale(${s}) translate(-175 -240)`}>
        <polygon points="60,120 175,40 290,120" fill="#ff7a8a" />
        <rect x="75" y="118" width="200" height="122" fill="#fff1dc" />
        {[0, 1, 2, 3, 4].map(i => (
          <rect key={i} x={87 + i * 37} y="138" width="28" height="30" rx="3"
            fill={i < d.Num_Bedrooms ? "#ffc93c" : "#8d7bb8"} />
        ))}
        <rect x="155" y="188" width="38" height="52" rx="18" fill="#5b2a86" />
        {Array.from({ length: d.Garage_Size }, (_, i) => (
          <g key={i}>
            <rect x={275 + i * 48} y="185" width="46" height="55" fill="#f6c9a8" />
            <rect x={280 + i * 48} y="198" width="36" height="42" fill="#7a5ba8" />
          </g>
        ))}
      </g>
    </svg>
  );
}

function App() {
  const [data, setData] = useState({
    Square_Footage: 2500, Num_Bedrooms: 3, Num_Bathrooms: 2, Year_Built: 1995,
    Lot_Size: 2.5, Garage_Size: 1, Neighborhood_Quality: 6,
  });
  const [price, setPrice] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (key, value) => { setData({ ...data, [key]: value }); setPrice(null); setError(""); };

  async function estimate() {
    setBusy(true); setError("");
    try {
      const res = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const out = await res.json();
      if (!res.ok) throw new Error(out.error);
      setPrice(out.price);
    } catch (e) {
      setError("Couldn't get an estimate. " + e.message);
    }
    setBusy(false);
  }

  return (
    <main>
      <section className="scene">
        <h1>What is your house worth?</h1>
        <p>Describe the home and get an estimate based on the 9 most similar houses.</p>
        <House d={data} />
        <div className="price" aria-live="polite">
          {price === null ? "" : "$" + Math.round(price).toLocaleString("en-US")}
        </div>
        {error && <p role="alert">{error}</p>}
      </section>
      <section className="panel">
        {SLIDERS.map(([key, label, min, max, step, fmt]) => (
          <div className="row" key={key}>
            <label className="head" htmlFor={key}>{label}<b>{fmt(data[key])}</b></label>
            <input id={key} type="range" min={min} max={max} step={step} value={data[key]}
              onChange={e => set(key, Number(e.target.value))} />
          </div>
        ))}
        {CHIPS.map(([key, label, options]) => (
          <div className="row" key={key} role="group" aria-label={label}>
            <div className="head">{label}</div>
            <div className="chips">
              {options.map(n => (
                <button key={n} aria-pressed={data[key] === n} onClick={() => set(key, n)}>{n}</button>
              ))}
            </div>
          </div>
        ))}
        <button className="go" onClick={estimate} disabled={busy}>
          {busy ? "Estimating..." : "Estimate price"}
        </button>
      </section>
    </main>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
</script>
</body>
</html>
"""


@app.get("/")
def home():
    return Response(PAGE, mimetype="text/html")


@app.errorhandler(404)
def not_found(_):
    # Any wrong address (such as /index.html) goes to the home page
    return redirect("/")


@app.post("/predict")
def predict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send the house details as JSON."), 400

    row = {}
    for name in FEATURES:
        low, high, whole = LIMITS[name]
        try:
            value = float(data[name])
        except (KeyError, TypeError, ValueError):
            return jsonify(error=f"{name} is missing or not a number."), 400
        if not low <= value <= high or (whole and not value.is_integer()):
            return jsonify(error=f"{name} must be between {low} and {high}."), 400
        row[name] = value

    price = model.predict(pd.DataFrame([row], columns=FEATURES))[0]
    return jsonify(price=float(price))


if __name__ == "__main__":
    app.run(port=5001, debug=False)