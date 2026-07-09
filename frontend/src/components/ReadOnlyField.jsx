export default function ReadOnlyField({ label, value, placeholder = 'Not provided', area = false }) {
  return (
    <label className={`field ${area ? 'field-area' : ''}`}>
      <span>{label}</span>
      <div className={`readonly-control ${!value ? 'placeholder' : ''}`}>{value || placeholder}</div>
    </label>
  );
}

