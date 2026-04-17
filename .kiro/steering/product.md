# Product: ShopMart

ShopMart is a 3-tier e-commerce web app with a React frontend, Node.js/Express backend, and SQLite database.

## Core Features
- Product catalog with 20 items across categories (Electronics, Kitchen, Sports, etc.), each with emoji, price, rating, and review count
- Product detail pages with description, quantity selector, add-to-cart, and customer reviews
- Shopping cart with quantity updates, item removal, order total, and clear cart
- Search and category filtering on the home page

## Pages
- `/` — Home: product grid with search/filter
- `/product/:id` — Product detail with reviews
- `/cart` — Cart management and checkout summary

## Data Model
- `products`: id, name, description, price, emoji, category, rating, review_count
- `reviews`: id, product_id, author, rating, comment, created_at
- `cart`: id, product_id, quantity
