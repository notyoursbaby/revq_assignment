import './ProductPage.css'
import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import axios from 'axios'
import ProductHeader from './ProductHeader'
import PriceTable from './PriceTable'
import AvailabilitySection from './AvailabilitySection'
const API_BASE = import.meta.env.VITE_API_BASE

export default function ProductPage() {
  const { id } = useParams()
  const [product, setProduct] = useState(null)
  const [platforms, setPlatforms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchProduct = async () => {
      try {
        setLoading(true)
        const response = await axios.get(`${API_BASE}/api/product/${id}`)
        setProduct(response.data.product)
        setPlatforms(response.data.platforms)
        setError(null)
      } catch (err) {
        setError(err.response?.data?.error || 'Failed to load product')
        setProduct(null)
        setPlatforms([])
      } finally {
        setLoading(false)
      }
    }

    fetchProduct()
  }, [id])

  if (loading) {
    return <div className="product-page loading">Loading...</div>
  }

  if (error) {
    return <div className="product-page error">Error: {error}</div>
  }

  if (!product) {
    return <div className="product-page empty">Product not found</div>
  }

  return (
    <div className="product-page">
      <ProductHeader product={product} />
      <div className="product-content">
        <PriceTable platforms={platforms} />
        <AvailabilitySection platforms={platforms} />
      </div>
    </div>
  )
}
