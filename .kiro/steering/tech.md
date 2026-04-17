# Tech Stack

## Frontend
- **React 19** with **Vite 8** (ES modules, `"type": "module"`)
- **React Router v7** for client-side routing
- **ESLint** with react-hooks and react-refresh plugins

## Backend
- **Node.js** with **Express 4** (CommonJS `require`)
- **sql.js** — SQLite compiled to WebAssembly; runs fully in-process, no native bindings
- **CORS** enabled for all origins
- Database file: `backend/shop.db` (auto-created and seeded on first run)

## Key Conventions
- Backend uses synchronous-style DB helpers (`run`, `get`, `all`, `runGetId`) from `db.js`; sql.js itself is sync so no async/await needed for queries
- DB is persisted to disk via `fs.writeFileSync` after every write operation
- Frontend proxies API calls via Vite's dev server — all fetch calls use `/api` (no hardcoded port)

## Common Commands

### Backend
```bash
cd backend
node server.js        # production
npm run dev           # development with nodemon (auto-reload)
```
Runs on `http://localhost:4000`

### Frontend
```bash
cd frontend
npm run dev           # development server
npm run build         # production build
npm run preview       # preview production build
npm run lint          # ESLint
```
Runs on `http://localhost:5173`
