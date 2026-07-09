import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  hcpName: '',
  date: '',
  time: '',
  interactionType: 'Meeting',
  attendees: '',
  topicsDiscussed: '',
  materialsShared: '',
  samplesDistributed: '',
  sentiment: 'Neutral', // Positive, Neutral, Negative
  outcomes: '',
  followUpActions: '',
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    updateField: (state, action) => {
      const { field, value } = action.payload;
      if (state.hasOwnProperty(field)) {
        state[field] = value;
      }
    },
    updateMultipleFields: (state, action) => {
      Object.keys(action.payload).forEach(key => {
        if (state.hasOwnProperty(key)) {
          state[key] = action.payload[key];
        }
      });
    },
    resetForm: () => initialState,
  },
});

export const { updateField, updateMultipleFields, resetForm } = interactionSlice.actions;
export default interactionSlice.reducer;
