import { createSlice, PayloadAction } from '@reduxjs/toolkit';

interface UiState {
  isRecording: boolean;
  hasRecorded: boolean;
  recordingMode: 'text' | 'audio' | 'video';
  showEvaluation: boolean;
  toastMessage: string | null;
  toastType: 'success' | 'error' | 'info';
}

const initialState: UiState = {
  isRecording: false,
  hasRecorded: false,
  recordingMode: 'text',
  showEvaluation: false,
  toastMessage: null,
  toastType: 'info',
};

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setRecording(state, action: PayloadAction<boolean>) {
      state.isRecording = action.payload;
    },
    setHasRecorded(state, action: PayloadAction<boolean>) {
      state.hasRecorded = action.payload;
    },
    setRecordingMode(state, action: PayloadAction<'text' | 'audio' | 'video'>) {
      state.recordingMode = action.payload;
    },
    setShowEvaluation(state, action: PayloadAction<boolean>) {
      state.showEvaluation = action.payload;
    },
    showToast(state, action: PayloadAction<{ message: string; type: 'success' | 'error' | 'info' }>) {
      state.toastMessage = action.payload.message;
      state.toastType = action.payload.type;
    },
    clearToast(state) {
      state.toastMessage = null;
    },
  },
});

export const {
  setRecording,
  setHasRecorded,
  setRecordingMode,
  setShowEvaluation,
  showToast,
  clearToast,
} = uiSlice.actions;

export default uiSlice.reducer;
