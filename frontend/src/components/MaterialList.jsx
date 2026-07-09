export default function MaterialList({ title, items = [] }) {
  return (
    <div className="info-list">
      <h3>{title}</h3>
      {items.length ? (
        <ul>
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      ) : (
        <p>No materials added.</p>
      )}
    </div>
  );
}

