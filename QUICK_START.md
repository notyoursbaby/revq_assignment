# RevQ - Price Comparison Assignment

> A complete take-home assignment demonstrating database design, product matching, backend API, and React frontend.

## 📋 What's Included

✅ **Database Design** (SQLite with 4 normalized tables)
✅ **Ingestion Script** (fuzzy product matching across platforms)
✅ **Backend API** (Flask with single endpoint)
✅ **React Frontend** (Vite with 5 components)
✅ **Comprehensive README** (architecture + decisions)

## 🚀 Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
python init_db.py
python ingest.py
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Then visit: http://localhost:3000/product/1

## 📚 Documentation

See [README.md](README.md) for:
- Schema design and rationale
- Cross-platform identity resolution algorithm
- Component tree and state management
- Known fragilities and next improvements

## 🎯 Core Features

| Feature | Solution |
|---|---|
| **Product Matching** | Token similarity (Jaccard) + brand + size |
| **Price Comparison** | Latest snapshot per platform |
| **Availability** | Pincode-based status |
| **State Management** | React component state (ProductPage parent) |

## 📁 Project Structure

```
backend/           # Flask API, ingestion, database
├── app.py         # REST endpoint
├── ingest.py      # Matching algorithm
├── init_db.py     # Schema
└── data/          # Sample JSON files

frontend/          # React + Vite
├── src/
│   ├── App.jsx    # Router
│   └── components/
│       ├── ProductPage (state container)
│       ├── ProductHeader
│       ├── PriceTable + PlatformRow
│       └── AvailabilitySection
└── package.json
```
