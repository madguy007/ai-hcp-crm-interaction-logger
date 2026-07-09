import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from '../features/interaction/interactionSlice.js';
import chatReducer from '../features/chat/chatSlice.js';
import hcpReducer from '../features/hcp/hcpSlice.js';

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
    chat: chatReducer,
    hcp: hcpReducer
  }
});

