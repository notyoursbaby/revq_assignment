import './PriceTable.css'
import PlatformRow from './PlatformRow'

export default function PriceTable({ platforms }) {
  if (platforms.length === 0) {
    return <div className="price-table empty">No platforms available</div>
  }

  const cheapest = Math.min(...platforms.map(p => p.price || Infinity))

  return (
    <div className="price-table">
      <h2>Price Comparison</h2>
      <table>
        <thead>
          <tr>
            <th>Platform</th>
            <th>Price</th>
            <th>MRP</th>
            <th>Discount</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {platforms.map(platform => (
            <PlatformRow 
              key={platform.platform}
              platform={platform}
              isCheapest={platform.price === cheapest}
            />
          ))}
        </tbody>
      </table>
    </div>
  )
}
