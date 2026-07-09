export default function TagList({ label, items = [], placeholder }) {
  return (
    <div className="field field-area">
      <span>{label}</span>
      <div className="readonly-control tag-surface">
        {items.length ? items.map((item) => <span className="tag" key={item}>{item}</span>) : <span className="placeholder">{placeholder}</span>}
      </div>
    </div>
  );
}

