import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { getCart } from '../api'

const CartContext = createContext()

export function CartProvider({ children }) {
  const [cartCount, setCartCount] = useState(0)

  const refreshCart = useCallback(async () => {
    try {
      const data = await getCart()
      const total = data.items.reduce((sum, i) => sum + i.quantity, 0)
      setCartCount(total)
    } catch {
      setCartCount(0)
    }
  }, [])

  useEffect(() => { refreshCart() }, [refreshCart])

  return (
    <CartContext.Provider value={{ cartCount, refreshCart }}>
      {children}
    </CartContext.Provider>
  )
}

export const useCart = () => useContext(CartContext)
