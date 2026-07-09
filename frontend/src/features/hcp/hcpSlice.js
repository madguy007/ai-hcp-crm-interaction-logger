import { createSlice } from '@reduxjs/toolkit';

const hcpSlice = createSlice({
  name: 'hcp',
  initialState: {
    searchResults: [],
    selectedHcp: null
  },
  reducers: {
    setSearchResults(state, action) {
      state.searchResults = action.payload;
    },
    setSelectedHcp(state, action) {
      state.selectedHcp = action.payload;
    }
  }
});

export const { setSearchResults, setSelectedHcp } = hcpSlice.actions;
export default hcpSlice.reducer;

