const initSqlJs = require('sql.js');
const fs = require('fs');
const path = require('path');

const DB_PATH = path.join(__dirname, 'shop.db');

let db;

// Persist DB to disk after every write
function save() {
  const data = db.export();
  fs.writeFileSync(DB_PATH, Buffer.from(data));
}

// Synchronous-style helpers (sql.js is sync)
function run(sql, params = []) {
  db.run(sql, params);
  save();
}

function get(sql, params = []) {
  const stmt = db.prepare(sql);
  stmt.bind(params);
  if (stmt.step()) {
    const row = stmt.getAsObject();
    stmt.free();
    return row;
  }
  stmt.free();
  return undefined;
}

function all(sql, params = []) {
  const stmt = db.prepare(sql);
  stmt.bind(params);
  const rows = [];
  while (stmt.step()) rows.push(stmt.getAsObject());
  stmt.free();
  return rows;
}

function runGetId(sql, params = []) {
  db.run(sql, params);
  const row = get('SELECT last_insert_rowid() as id');
  save();
  return row.id;
}

async function init() {
  const SQL = await initSqlJs();
  if (fs.existsSync(DB_PATH)) {
    const fileBuffer = fs.readFileSync(DB_PATH);
    db = new SQL.Database(fileBuffer);
  } else {
    db = new SQL.Database();
  }

  run(`CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, description TEXT, price REAL NOT NULL,
    emoji TEXT NOT NULL, category TEXT,
    rating REAL DEFAULT 4.0, review_count INTEGER DEFAULT 0
  )`);
  run(`CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL, author TEXT NOT NULL,
    rating INTEGER NOT NULL, comment TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (product_id) REFERENCES products(id)
  )`);
  run(`CREATE TABLE IF NOT EXISTS cart (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL, quantity INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (product_id) REFERENCES products(id)
  )`);

  const row = get('SELECT COUNT(*) as c FROM products');
  if (!row || row.c === 0) await seed();
}

async function seed() {
  const products = [
    ['Wireless Headphones', 'Premium noise-cancelling over-ear headphones with 30hr battery life.', 79.99, '🎧', 'Electronics', 4.5, 128],
    ['Running Shoes', 'Lightweight breathable sneakers perfect for daily runs and gym sessions.', 59.99, '👟', 'Footwear', 4.3, 95],
    ['Coffee Maker', 'Programmable 12-cup drip coffee maker with built-in grinder.', 49.99, '☕', 'Kitchen', 4.6, 210],
    ['Yoga Mat', 'Non-slip eco-friendly yoga mat, 6mm thick with carrying strap.', 29.99, '🧘', 'Sports', 4.7, 312],
    ['Sunglasses', 'Polarized UV400 protection sunglasses with titanium frame.', 39.99, '🕶️', 'Accessories', 4.2, 74],
    ['Backpack', '30L waterproof hiking backpack with laptop compartment.', 54.99, '🎒', 'Bags', 4.4, 156],
    ['Smart Watch', 'Fitness tracker with heart rate monitor, GPS, and 7-day battery.', 129.99, '⌚', 'Electronics', 4.5, 289],
    ['Desk Lamp', 'LED desk lamp with adjustable brightness and USB charging port.', 34.99, '💡', 'Home', 4.3, 88],
    ['Water Bottle', 'Insulated stainless steel bottle, keeps drinks cold 24hrs.', 24.99, '🍶', 'Sports', 4.8, 445],
    ['Notebook Set', 'Set of 3 hardcover dotted notebooks, A5 size, 200 pages each.', 19.99, '📓', 'Stationery', 4.6, 167],
    ['Bluetooth Speaker', 'Portable waterproof speaker with 360° sound and 12hr playtime.', 44.99, '🔊', 'Electronics', 4.4, 203],
    ['Cooking Pan', 'Non-stick ceramic frying pan, oven-safe up to 450°F, 10 inch.', 37.99, '🍳', 'Kitchen', 4.5, 134],
    ['Plant Pot Set', 'Set of 5 terracotta pots with drainage holes and bamboo trays.', 22.99, '🪴', 'Home', 4.7, 91],
    ['Mechanical Keyboard', 'Compact TKL mechanical keyboard with RGB backlight, blue switches.', 89.99, '⌨️', 'Electronics', 4.6, 178],
    ['Scented Candle', 'Hand-poured soy wax candle, lavender & vanilla, 50hr burn time.', 18.99, '🕯️', 'Home', 4.8, 523],
    ['Resistance Bands', 'Set of 5 latex resistance bands with door anchor and handles.', 16.99, '💪', 'Sports', 4.5, 267],
    ['Ceramic Mug', 'Handmade ceramic coffee mug, 14oz, microwave and dishwasher safe.', 14.99, '🫖', 'Kitchen', 4.7, 389],
    ['Puzzle 1000pc', '1000-piece jigsaw puzzle featuring a scenic mountain landscape.', 21.99, '🧩', 'Toys', 4.4, 112],
    ['Lip Balm Set', 'Set of 6 organic beeswax lip balms in assorted flavors.', 12.99, '💄', 'Beauty', 4.6, 298],
    ['Desk Organizer', 'Bamboo desktop organizer with 6 compartments and phone stand.', 27.99, '🗂️', 'Stationery', 4.3, 143],
  ];
  for (const p of products) {
    run('INSERT INTO products (name,description,price,emoji,category,rating,review_count) VALUES (?,?,?,?,?,?,?)', p);
  }
  const reviews = [
    [1, 'Alice M.', 5, 'Amazing sound quality, very comfortable for long sessions!'],
    [1, 'Bob K.', 4, 'Great headphones but the ear cups get warm after a while.'],
    [1, 'Carol T.', 5, 'Best purchase I made this year. Noise cancellation is top notch.'],
    [2, 'David R.', 4, 'Very comfortable and lightweight. Good for daily runs.'],
    [2, 'Emma S.', 5, 'Perfect fit and great cushioning. Highly recommend!'],
    [3, 'Frank L.', 5, 'Makes great coffee every morning. Easy to clean too.'],
    [3, 'Grace H.', 4, 'Good machine but the carafe could be bigger.'],
    [7, 'Henry P.', 5, 'Tracks everything accurately. Battery lasts all week!'],
    [7, 'Iris W.', 4, 'Love the GPS feature. App could use some improvements.'],
    [9, 'Jack N.', 5, 'Keeps my water cold all day. Worth every penny!'],
  ];
  for (const r of reviews) {
    run('INSERT INTO reviews (product_id,author,rating,comment) VALUES (?,?,?,?)', r);
  }
}

module.exports = { run, get, all, runGetId, init };
