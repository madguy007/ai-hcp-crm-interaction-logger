import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';
import { saveManualInteraction } from '../../services/api.js';
import { submitChatMessage } from '../chat/chatSlice.js';

export const saveStructuredInteraction = createAsyncThunk('interaction/saveStructured', async (interaction, { getState }) => {
  const { sessionId } = getState().chat;
  return saveManualInteraction({ sessionId, interaction });
});

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    currentInteraction: null,
    loading: false,
    error: null
  },
  reducers: {
    setCurrentInteraction(state, action) {
      state.currentInteraction = action.payload;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitChatMessage.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(submitChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.currentInteraction = action.payload.interaction;
      })
      .addCase(submitChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(saveStructuredInteraction.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(saveStructuredInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.currentInteraction = action.payload;
      })
      .addCase(saveStructuredInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      });
  }
});

export const { setCurrentInteraction } = interactionSlice.actions;
export default interactionSlice.reducer;
