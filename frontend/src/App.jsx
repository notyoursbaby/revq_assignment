import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import ProductPage from './components/ProductPage'
import './App.css'

function HomePage() {
  return (
    <div className="home-page">
      <h1>RevQ - Price Comparison</h1>
      <p>Compare prices across Blinkit, Zepto, and Instamart</p>
      <div className="product-links">
        <Link to="/product/1">Product 1</Link>
        <Link to="/product/2">Product 2</Link>
        <Link to="/product/3">Product 3</Link>
      </div>
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <nav className="navbar">
        <Link to="/" className="logo">RevQ</Link>
      </nav>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/product/:id" element={<ProductPage />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
