# Project Structure

```
/
├── backend/
│   ├── server.js       # Express app, all API route handlers
│   ├── db.js           # sql.js init, seed data, and DB helper functions
│   ├── shop.db         # SQLite database file (auto-generated)
│   └── package.json
│
├── frontend/
│   ├── src/
│   │   ├── api.js              # All fetch calls to the backend — single source of truth for API
│   │   ├── App.jsx             # Root component: router setup and CartProvider wrapper
│   │   ├── main.jsx            # React entry point
│   │   ├── App.css / index.css # Global styles
│   │   ├── components/
│   │   │   ├── Navbar.jsx      # Top nav with cart count badge
│   │   │   └── ProductCard.jsx # Reusable product grid card
│   │   ├── context/
│   │   │   └── CartContext.jsx # Cart item count state, shared via useCart() hook
│   │   └── pages/
│   │       ├── HomePage.jsx    # Product grid with search/filter
│   │       ├── ProductPage.jsx # Product detail, reviews, add-to-cart
│   │       └── CartPage.jsx    # Cart items, quantity controls, totals
│   ├── public/                 # Static assets (favicon, icons)
│   ├── index.html
│   └── package.json
│
└── README.md
```

## Conventions
- All backend API logic lives in `server.js`; DB access goes through helpers in `db.js` only
- All frontend API calls go through `frontend/src/api.js` — never fetch directly from components
- Shared state uses React Context (`context/`); keep context minimal (currently only cart count)
- Pages live in `pages/`, reusable UI in `components/`
- No state management library — useState/useContext only
