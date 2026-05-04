import './PlatformRow.css'

export default function PlatformRow({ platform, isCheapest }) {
  const formatDate = (dateString) => {
    if (!dateString) return 'N/A'
    return new Date(dateString).toLocaleDateString('en-IN', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <tr className={`platform-row ${isCheapest ? 'cheapest' : ''}`}>
      <td className="platform-name">
        <strong>{platform.platform}</strong>
        <small>{formatDate(platform.last_scraped)}</small>
      </td>
      <td className="price">₹{platform.price}</td>
      <td className="mrp">₹{platform.mrp}</td>
      <td className="discount">
        {platform.discount > 0 ? `${platform.discount}%` : '—'}
      </td>
      <td className="status">
        {platform.available_pincodes > 0 ? (
          <span className="available">
            {platform.available_pincodes}/{platform.total_pincodes} pincodes
          </span>
        ) : (
          <span className="unavailable">Out of stock</span>
        )}
      </td>
    </tr>
  )
}
