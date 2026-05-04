import './ProductHeader.css'

export default function ProductHeader({ product }) {
  return (
    <div className="product-header">
      <div className="header-image">
        <img src={product.image_url} alt={product.name} />
      </div>
      <div className="header-info">
        <h1>{product.name}</h1>
        <p className="brand">{product.brand}</p>
        <p className="size">{product.size}</p>
      </div>
    </div>
  )
}
