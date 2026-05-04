import './AvailabilitySection.css'

export default function AvailabilitySection({ platforms }) {
  return (
    <div className="availability-section">
      <h2>Availability</h2>
      <div className="availability-list">
        {platforms.map(platform => (
          <div key={platform.platform} className="availability-item">
            <h3>{platform.platform}</h3>
            <p className="availability-status">
              Live in {platform.available_pincodes} of {platform.total_pincodes} pincodes
            </p>
            <p className="last-scraped">
              Last updated: {new Date(platform.last_scraped).toLocaleString('en-IN')}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}
