import ReadOnlyField from './ReadOnlyField.jsx';

export default function FollowUpSection({ followUp }) {
  return (
    <section className="form-section">
      <h2>Follow-up</h2>
      <div className="form-grid">
        <ReadOnlyField label="Follow-up Required" value={followUp ? 'Yes' : 'No'} />
        <ReadOnlyField label="Follow-up Date" value={followUp?.due_date} />
      </div>
      <ReadOnlyField label="Next Action" value={followUp?.purpose} area />
    </section>
  );
}

