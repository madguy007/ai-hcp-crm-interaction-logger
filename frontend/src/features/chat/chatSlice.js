import { createAsyncThunk, createSlice, nanoid } from '@reduxjs/toolkit';
import { sendChatMessage } from '../../services/api.js';

function getSessionId() {
  const existing = window.sessionStorage.getItem('ai-hcp-crm-interaction-logger-session');
  if (existing) return existing;
  const id = crypto.randomUUID ? crypto.randomUUID() : nanoid();
  window.sessionStorage.setItem('ai-hcp-crm-interaction-logger-session', id);
  return id;
}

export const submitChatMessage = createAsyncThunk('chat/submit', async (message, { getState }) => {
  const { sessionId } = getState().chat;
  return sendChatMessage({ sessionId, message });
});

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    sessionId: getSessionId(),
    messages: [
      {
        id: 'guidance',
        role: 'assistant',
        content:
          "Log interaction details here, for example: 'Met Dr. Anjali Sharma, discussed Product-X efficacy, positive sentiment, shared brochure' or ask for help.",
        toolsUsed: []
      }
    ],
    sending: false,
    error: null
  },
  reducers: {
    clearChatError(state) {
      state.error = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitChatMessage.pending, (state, action) => {
        state.sending = true;
        state.error = null;
        state.messages.push({ id: nanoid(), role: 'user', content: action.meta.arg, toolsUsed: [] });
      })
      .addCase(submitChatMessage.fulfilled, (state, action) => {
        state.sending = false;
        state.messages.push({
          id: nanoid(),
          role: 'assistant',
          content: action.payload.message,
          toolsUsed: action.payload.tools_used || []
        });
      })
      .addCase(submitChatMessage.rejected, (state, action) => {
        state.sending = false;
        state.error = action.error.message;
        state.messages.push({
          id: nanoid(),
          role: 'assistant',
          content: action.error.message || 'Something went wrong.',
          toolsUsed: []
        });
      });
  }
});

export const { clearChatError } = chatSlice.actions;
export default chatSlice.reducer;
