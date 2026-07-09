export default function SampleList({ items = [] }) {
  return (
    <div className="info-list">
      <h3>Samples Distributed</h3>
      {items.length ? (
        <ul>
          {items.map((item) => (
            <li key={`${item.product_name}-${item.quantity}`}>
              {item.quantity} x {item.product_name}
            </li>
          ))}
        </ul>
      ) : (
        <p>No samples recorded.</p>
      )}
    </div>
  );
}

