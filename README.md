# Nassau Candy — Product Line Profitability Analytics

> Industrial-grade full-stack analytics platform for product margin intelligence.

---

## Architecture Overview

```
nassau_candy/
├── config/
│   └── settings.yaml           ← Central config: thresholds, factories, CORS, logging
├── backend/
│   ├── core/
│   │   └── config.py           ← Typed Pydantic settings loader (lru_cache)
│   ├── services/
│   │   ├── data_service.py     ← CSV loader, filtered DataFrame provider (singleton)
│   │   └── kpi_service.py      ← Pure KPI computation functions
│   ├── api/
│   │   ├── models/schemas.py   ← FilterParams + APIResponse Pydantic models
│   │   └── routes/
│   │       ├── meta.py         ← GET  /api/meta
│   │       ├── overview.py     ← POST /api/kpi/overview
│   │       ├── products.py     ← POST /api/kpi/products
│   │       ├── divisions.py    ← POST /api/kpi/divisions
│   │       ├── pareto.py       ← POST /api/kpi/pareto
│   │       ├── cost_diagnostics.py  ← POST /api/kpi/cost-diagnostics
│   │       └── analytics.py    ← POST /api/kpi/trend + /api/kpi/volatility
│   └── data/
│       └── nassau_candy_cleaned.csv
├── frontend/
│   └── dashboard.html          ← Standalone Plotly dashboard (no build step needed)
├── main.py                     ← FastAPI app entry point
├── requirements.txt
└── README.md
```

---

## API Endpoints

All POST endpoints accept a JSON `FilterParams` body (all fields optional):

```json
{
  "start_date": "2024-01-01",
  "end_date": "2025-12-31",
  "divisions": ["Chocolate", "Sugar"],
  "products": ["Wonka Bar - Milk Chocolate"],
  "min_margin": 40.0,
  "max_margin": 100.0
}
```

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/api/meta` | Date range, divisions, products |
| POST | `/api/kpi/overview` | Total sales, profit, margin KPIs |
| POST | `/api/kpi/products` | Per-product profitability leaderboard |
| POST | `/api/kpi/divisions` | Division-level aggregation |
| POST | `/api/kpi/pareto` | Pareto / profit concentration analysis |
| POST | `/api/kpi/cost-diagnostics` | Cost vs margin risk flags |
| POST | `/api/kpi/trend` | Monthly + quarterly time-series |
| POST | `/api/kpi/volatility` | Margin volatility by product |
| GET | `/docs` | Interactive Swagger UI |

---

## Configuration (`config/settings.yaml`)

Key tunable parameters:

```yaml
kpis:
  gross_margin_thresholds:
    high: 70.0      # "High" margin label
    medium: 50.0    # "Medium" margin label
    low: 30.0       # "Low" margin label
  margin_risk_threshold: 40.0   # Products below this % are flagged at risk
  pareto_target: 80.0           # The % used in Pareto concentration analysis
```

To adjust risk thresholds, change `settings.yaml` — no code changes needed.

---

## Setup & Run

### Backend (FastAPI)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the API server
python main.py
# or
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 3. Access Swagger docs
open http://localhost:8000/docs
```

### Frontend (Standalone HTML)

The dashboard is a **zero-dependency standalone file** — no Node.js, no build step.

```bash
# Simply open in browser
open frontend/dashboard.html

# Or serve via Python
python -m http.server 3000
# then open http://localhost:3000/frontend/dashboard.html
```

To connect the frontend to the live backend API, replace the embedded `DATA` constant in `dashboard.html` with fetch calls to each `/api/kpi/*` endpoint.

### React Frontend (Production)

For a production React setup, replace the `frontend/` directory with:

```bash
npm create vite@latest frontend -- --template react
cd frontend
npm install plotly.js-dist react-plotly.js axios
```

Then use the API client pattern:

```javascript
// frontend/src/api/client.js
const BASE = 'http://localhost:8000';

export async function fetchKPI(endpoint, filters = {}) {
  const res = await fetch(`${BASE}/api/kpi/${endpoint}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(filters),
  });
  const json = await res.json();
  if (!json.success) throw new Error(json.error);
  return json.data;
}
```

---

## KPI Definitions

| KPI | Formula |
|-----|---------|
| Gross Margin % | `Gross Profit / Sales × 100` |
| Profit per Unit | `Gross Profit / Units` |
| Revenue Contribution % | `Product Sales / Total Sales × 100` |
| Profit Contribution % | `Product Profit / Total Profit × 100` |
| Cost Ratio % | `Cost / Sales × 100` |
| Margin Risk Flag | `Gross Margin % < margin_risk_threshold (config)` |

---

## Dataset Summary (nassau_candy_cleaned.csv)

| Field | Details |
|-------|---------|
| Records | 10,194 rows |
| Date Range | Jan 2024 – Dec 2025 |
| Divisions | Chocolate, Sugar, Other |
| Products | 15 unique SKUs |
| Derived Columns | Gross Margin %, Profit/Unit, Revenue/Unit, Cost/Unit, Year, Month, Quarter |
| Validation | ✅ Zero nulls · ✅ No negative sales/profit · ✅ All derived columns verified |

---

## Key Findings

1. **Chocolate dominates**: 92.88% of revenue, 95.06% of profit across 5 products
2. **Kazookles is the only margin-risk product**: 7.69% gross margin (cost ratio 92.31%) — recommend repricing or discontinuation review
3. **Pareto concentration**: Top 5 Wonka Bar variants generate 95% of all profit
4. **Sugar division underutilized**: 7 products generating only 0.30% of revenue
5. **Margin stability**: 65.9% blended margin is consistent ±1.5% across all 24 months
6. **Other division inefficiency**: Lickable Wallpaper has 50% margin but Kazookles drags division to 44.84%
