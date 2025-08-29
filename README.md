# Customer Upsell (Flask)

A polished Flask web app to upload telecom data, preview & summarize it, view auto-generated EDA charts, and show result recommendations.

## Quickstart

```bash
cd customer_upsell_project
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
flask --app app.py run --reload
```

Open http://127.0.0.1:5000

- **Home** → Launch button to Data page
- **Data** → Upload `.csv`, view columns, preview, summary, and pandas info
- **EDA** → See charts (auto-generated after upload or placeholders before)
- **Result** → Placeholder NBAs / offers (wire up your model logic)
- **Contact** → Project contacts

## Notes
- Charts are saved under `static/charts/`. Placeholders exist in `static/images/`.
