const express = require('express');
const cors = require('cors');
const { run, get, all, runGetId, init } = require('./db');

const app = express();
app.use(cors());
app.use(express.json());

// ── Products ──────────────────────────────────────────────

app.get('/api/products', (req, res) => {
  try { res.json(all('SELECT * FROM products')); }
  catch (e) { res.status(500).json({ error: e.message }); }
});

app.get('/api/products/:id', (req, res) => {
  try {
    const p = get('SELECT * FROM products WHERE id = ?', [req.params.id]);
    if (!p) return res.status(404).json({ error: 'Not found' });
    res.json(p);
  } catch (e) { res.status(500).json({ error: e.message }); }
});

// ── Reviews ───────────────────────────────────────────────

app.get('/api/products/:id/reviews', (req, res) => {
  try {
    res.json(all('SELECT * FROM reviews WHERE product_id = ? ORDER BY created_at DESC', [req.params.id]));
  } catch (e) { res.status(500).json({ error: e.message }); }
});

app.post('/api/products/:id/reviews', (req, res) => {
  try {
    const { author, rating, comment } = req.body;
    if (!author || !rating) return res.status(400).json({ error: 'author and rating required' });

    const newId = runGetId(
      'INSERT INTO reviews (product_id,author,rating,comment) VALUES (?,?,?,?)',
      [req.params.id, author, rating, comment || '']
    );

    const avg = get('SELECT AVG(rating) as avg, COUNT(*) as cnt FROM reviews WHERE product_id = ?', [req.params.id]);
    run('UPDATE products SET rating = ?, review_count = ? WHERE id = ?',
      [Math.round(avg.avg * 10) / 10, avg.cnt, req.params.id]);

    res.status(201).json({ id: newId, author, rating, comment });
  } catch (e) { res.status(500).json({ error: e.message }); }
});

// ── Cart ──────────────────────────────────────────────────

app.get('/api/cart', (req, res) => {
  try {
    const items = all(`
      SELECT cart.id, cart.quantity, products.id as product_id,
             products.name, products.price, products.emoji
      FROM cart JOIN products ON cart.product_id = products.id
    `);
    const total = Math.round(items.reduce((s, i) => s + i.price * i.quantity, 0) * 100) / 100;
    res.json({ items, total });
  } catch (e) { res.status(500).json({ error: e.message }); }
});

app.post('/api/cart', (req, res) => {
  try {
    const { product_id, quantity = 1 } = req.body;
    if (!product_id) return res.status(400).json({ error: 'product_id required' });
    const product = get('SELECT id FROM products WHERE id = ?', [product_id]);
    if (!product) return res.status(404).json({ error: 'Product not found' });

    const existing = get('SELECT id FROM cart WHERE product_id = ?', [product_id]);
    if (existing) {
      run('UPDATE cart SET quantity = quantity + ? WHERE product_id = ?', [quantity, product_id]);
    } else {
      run('INSERT INTO cart (product_id, quantity) VALUES (?, ?)', [product_id, quantity]);
    }
    res.status(201).json({ message: 'Added to cart' });
  } catch (e) { res.status(500).json({ error: e.message }); }
});

app.put('/api/cart/:id', (req, res) => {
  try {
    const { quantity } = req.body;
    if (!quantity || quantity < 1) return res.status(400).json({ error: 'quantity must be >= 1' });
    const item = get('SELECT id FROM cart WHERE id = ?', [req.params.id]);
    if (!item) return res.status(404).json({ error: 'Cart item not found' });
    run('UPDATE cart SET quantity = ? WHERE id = ?', [quantity, req.params.id]);
    res.json({ message: 'Updated' });
  } catch (e) { res.status(500).json({ error: e.message }); }
});

app.delete('/api/cart/:id', (req, res) => {
  try {
    const item = get('SELECT id FROM cart WHERE id = ?', [req.params.id]);
    if (!item) return res.status(404).json({ error: 'Cart item not found' });
    run('DELETE FROM cart WHERE id = ?', [req.params.id]);
    res.json({ message: 'Removed' });
  } catch (e) { res.status(500).json({ error: e.message }); }
});

app.delete('/api/cart', (req, res) => {
  try {
    run('DELETE FROM cart');
    res.json({ message: 'Cart cleared' });
  } catch (e) { res.status(500).json({ error: e.message }); }
});

const PORT = process.env.PORT || 4000;
init().then(() => {
  app.listen(PORT, () => console.log(`Backend running on http://localhost:${PORT}`));
}).catch(err => { console.error('DB init failed:', err); process.exit(1); });
