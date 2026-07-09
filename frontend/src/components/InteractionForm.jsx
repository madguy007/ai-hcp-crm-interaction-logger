import { Calendar, Clock, Mic, Save } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { saveStructuredInteraction } from '../features/interaction/interactionSlice.js';
import FollowUpSection from './FollowUpSection.jsx';
import MaterialList from './MaterialList.jsx';
import SampleList from './SampleList.jsx';

const emptyForm = {
  hcp_name: '',
  interaction_type: 'Meeting',
  interaction_date: '',
  interaction_time: '',
  attendees: '',
  topics_discussed: '',
  sentiment: '',
  materials_shared: '',
  samples_distributed: ''
};

function joinList(items = []) {
  return items.join(', ');
}

function sampleText(items = []) {
  return items.map((item) => `${item.product_name}: ${item.quantity}`).join('\n');
}

function parseList(value) {
  return value
    .split(/[\n,]/)
    .map((item) => item.trim())
    .filter(Boolean);
}

function parseSamples(value) {
  return value
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => {
      const [name, quantity] = line.split(':');
      return {
        product_name: (name || line).trim(),
        quantity: Number.parseInt(quantity, 10) || 1
      };
    });
}

function hcpName(interaction) {
  return interaction?.hcp?.name || '';
}

export default function InteractionForm({ interaction }) {
  const dispatch = useDispatch();
  const { loading, error } = useSelector((state) => state.interaction);
  const [form, setForm] = useState(emptyForm);

  useEffect(() => {
    if (!interaction) return;
    setForm({
      hcp_name: hcpName(interaction),
      interaction_type: interaction.interaction_type || 'Meeting',
      interaction_date: interaction.interaction_date || '',
      interaction_time: interaction.interaction_time ? interaction.interaction_time.slice(0, 5) : '',
      attendees: joinList(interaction.attendees || []),
      topics_discussed: joinList(interaction.topics_discussed || []),
      sentiment: interaction.sentiment || '',
      materials_shared: joinList(interaction.materials_shared || []),
      samples_distributed: sampleText(interaction.samples_distributed || [])
    });
  }, [interaction]);

  const update = (field) => (event) => {
    setForm((current) => ({ ...current, [field]: event.target.value }));
  };

  const submit = (event) => {
    event.preventDefault();
    dispatch(
      saveStructuredInteraction({
        hcp_name: form.hcp_name || null,
        interaction_type: form.interaction_type || null,
        interaction_date: form.interaction_date || null,
        interaction_time: form.interaction_time || null,
        attendees: parseList(form.attendees),
        topics_discussed: parseList(form.topics_discussed),
        sentiment: form.sentiment || null,
        materials_shared: parseList(form.materials_shared),
        samples_distributed: parseSamples(form.samples_distributed)
      })
    );
  };

  return (
    <section className="crm-panel">
      <form className="crm-scroll" onSubmit={submit}>
        <div className="form-title-row">
          <h1>Log HCP Interaction</h1>
          <button className="save-structured" type="submit" disabled={loading}>
            <Save size={17} />
            Save Form
          </button>
        </div>

        <section className="form-section">
          <h2>Interaction Details</h2>
          <div className="form-grid">
            <label className="field">
              <span>HCP Name</span>
              <input className="editable-control" value={form.hcp_name} onChange={update('hcp_name')} placeholder="Search or select HCP..." />
            </label>
            <label className="field">
              <span>Interaction Type</span>
              <select className="editable-control" value={form.interaction_type} onChange={update('interaction_type')}>
                <option>Meeting</option>
                <option>Call</option>
                <option>Email</option>
                <option>Conference</option>
                <option>Other</option>
              </select>
            </label>
            <label className="field icon-field">
              <span>Date</span>
              <div className="editable-icon-control">
                <input value={form.interaction_date} onChange={update('interaction_date')} type="date" />
                <Calendar size={17} />
              </div>
            </label>
            <label className="field icon-field">
              <span>Time</span>
              <div className="editable-icon-control">
                <input value={form.interaction_time} onChange={update('interaction_time')} type="time" />
                <Clock size={17} />
              </div>
            </label>
          </div>
          <label className="field">
            <span>Attendees</span>
            <input className="editable-control" value={form.attendees} onChange={update('attendees')} placeholder="Enter names separated by commas..." />
          </label>
          <label className="field field-area">
            <span>Topics Discussed</span>
            <textarea className="editable-control" value={form.topics_discussed} onChange={update('topics_discussed')} placeholder="Enter key discussion points..." />
          </label>
          <button className="voice-link" type="button" disabled>
            <Mic size={15} />
            Summarize from Voice Note (Requires Consent)
          </button>
        </section>

        <section className="form-section">
          <h2>Materials Shared / Samples Distributed</h2>
          <div className="form-grid">
            <label className="field field-area">
              <span>Materials Shared</span>
              <textarea className="editable-control" value={form.materials_shared} onChange={update('materials_shared')} placeholder="CardioX Efficacy Brochure" />
            </label>
            <label className="field field-area">
              <span>Samples Distributed</span>
              <textarea className="editable-control" value={form.samples_distributed} onChange={update('samples_distributed')} placeholder="CardioX starter samples: 3" />
            </label>
          </div>
          <div className="material-row compact-preview">
            <MaterialList title="Saved Materials" items={interaction?.materials_shared || []} />
            <SampleList items={interaction?.samples_distributed || []} />
          </div>
        </section>

        <section className="form-section">
          <h2>Interaction Outcome</h2>
          <label className="field">
            <span>Sentiment</span>
            <select className="editable-control" value={form.sentiment} onChange={update('sentiment')}>
              <option value="">Not captured</option>
              <option>Positive</option>
              <option>Neutral</option>
              <option>Negative</option>
            </select>
          </label>
        </section>

        <FollowUpSection followUp={interaction?.follow_up} />
        {error && <p className="form-error">{error}</p>}
      </form>
    </section>
  );
}
