import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { useDispatch, useSelector } from 'react-redux';
import { useDropzone } from 'react-dropzone';
import { uploadResume } from '../api/resumeApi';
import { startInterview } from '../api/interviewApi';
import {
  setUploading,
  setResumeData,
  setSelectedRole,
  setStarting,
  setCurrentQuestion,
  setError,
} from '../store/slices/sessionSlice';
import { RootState } from '../store';

export default function Upload() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { inferredRoles, sessionId, isUploading, isStarting, error } = useSelector(
    (state: RootState) => state.session
  );
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [chosenRoleId, setChosenRoleId] = useState<string>('');

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    onDrop: (acceptedFiles) => {
      if (acceptedFiles[0]) setSelectedFile(acceptedFiles[0]);
    },
  });

  async function handleUpload() {
    if (!selectedFile) return;
    dispatch(setUploading(true));
    dispatch(setError(null));
    try {
      const data = await uploadResume(selectedFile);
      dispatch(setResumeData(data));
      if (data.inferred_roles.length > 0) {
        setChosenRoleId(data.inferred_roles[0].role_id);
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Upload failed';
      dispatch(setError(msg));
    } finally {
      dispatch(setUploading(false));
    }
  }

  async function handleStartInterview() {
    if (!sessionId || !chosenRoleId) return;
    const role = inferredRoles.find((r) => r.role_id === chosenRoleId);
    if (!role) return;
    dispatch(setSelectedRole({ roleId: chosenRoleId, roleTitle: role.title }));
    dispatch(setStarting(true));
    dispatch(setError(null));
    try {
      const question = await startInterview(sessionId, chosenRoleId);
      dispatch(setCurrentQuestion(question));
      navigate('/interview');
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Failed to start interview';
      dispatch(setError(msg));
    } finally {
      dispatch(setStarting(false));
    }
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4 py-12">
      <div className="w-full max-w-2xl">
        <h1 className="text-3xl font-bold text-white mb-2">Upload Your Resume</h1>
        <p className="text-slate-400 mb-8">We'll analyze your resume and suggest the best interview track.</p>

        {/* Dropzone */}
        {!inferredRoles.length && (
          <>
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors
                ${isDragActive ? 'border-blue-500 bg-blue-950/30' : 'border-slate-700 hover:border-slate-500'}`}
            >
              <input {...getInputProps()} />
              <div className="text-5xl mb-4">📄</div>
              {selectedFile ? (
                <p className="text-blue-400 font-medium">{selectedFile.name}</p>
              ) : isDragActive ? (
                <p className="text-blue-400">Drop your PDF here...</p>
              ) : (
                <>
                  <p className="text-slate-300 font-medium mb-1">Drag & drop your resume PDF</p>
                  <p className="text-slate-500 text-sm">or click to browse</p>
                </>
              )}
            </div>

            {selectedFile && (
              <button
                className="btn-primary w-full mt-4"
                onClick={handleUpload}
                disabled={isUploading}
              >
                {isUploading ? 'Analyzing Resume...' : 'Analyze Resume'}
              </button>
            )}
          </>
        )}

        {error && (
          <div className="mt-4 p-4 bg-red-950/50 border border-red-800 rounded-lg text-red-400 text-sm">
            {error}
          </div>
        )}

        {/* Role Selection */}
        {inferredRoles.length > 0 && (
          <div className="space-y-4">
            <div className="card">
              <h2 className="text-lg font-semibold text-white mb-1">Inferred Roles</h2>
              <p className="text-slate-400 text-sm mb-4">Select the role you want to be interviewed for:</p>
              <div className="space-y-3">
                {inferredRoles.map((role) => (
                  <label
                    key={role.role_id}
                    className={`flex items-start gap-3 p-4 rounded-lg border cursor-pointer transition-colors
                      ${chosenRoleId === role.role_id
                        ? 'border-blue-500 bg-blue-950/30'
                        : 'border-slate-700 hover:border-slate-600'
                      }`}
                  >
                    <input
                      type="radio"
                      name="role"
                      value={role.role_id}
                      checked={chosenRoleId === role.role_id}
                      onChange={() => setChosenRoleId(role.role_id)}
                      className="mt-1"
                    />
                    <div className="flex-1">
                      <div className="flex items-center justify-between">
                        <span className="font-medium text-white">{role.title}</span>
                        <span className="text-xs text-blue-400 font-medium">
                          {Math.round(role.confidence * 100)}% match
                        </span>
                      </div>
                      <p className="text-slate-400 text-sm mt-1">{role.reasoning}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <button
                className="btn-primary"
                onClick={handleStartInterview}
                disabled={isStarting || !chosenRoleId}
              >
                {isStarting ? 'Preparing...' : 'Start Interview'}
              </button>
              <button
                className="btn-secondary"
                onClick={() => navigate('/jobs')}
                disabled={!sessionId}
              >
                Find Jobs
              </button>
            </div>

            <button
              className="btn-secondary w-full"
              onClick={() => {
                setSelectedFile(null);
                setChosenRoleId('');
                dispatch(setError(null));
              }}
            >
              Upload Different Resume
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
