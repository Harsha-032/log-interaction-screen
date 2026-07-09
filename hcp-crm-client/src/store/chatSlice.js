import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  messages: [
    { id: 1, role: 'assistant', text: "Log interaction details here (e.g., 'Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure') or ask for help." }
  ],
  isLoading: false,
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    addMessage: (state, action) => {
      state.messages.push({
        id: Date.now(),
        role: action.payload.role,
        text: action.payload.text,
      });
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
  },
});

export const { addMessage, setLoading } = chatSlice.actions;
export default chatSlice.reducer;
