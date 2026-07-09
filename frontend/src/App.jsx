import { useSelector } from 'react-redux';
import AIAssistant from './components/AIAssistant.jsx';
import InteractionForm from './components/InteractionForm.jsx';

export default function App() {
  const interaction = useSelector((state) => state.interaction.currentInteraction);

  return (
    <main className="app-shell">
      <InteractionForm interaction={interaction} />
      <AIAssistant />
    </main>
  );
}

