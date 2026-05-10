import { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { submitAnswer, analyzeAudio, analyzeVideo } from '../api/interviewApi';
import { setAnswerResult, setSubmitting, setError, setCurrentQuestion } from '../store/slices/sessionSlice';
import { setRecording, setHasRecorded, setRecordingMode } from '../store/slices/uiSlice';
import { RootState } from '../store';

export default function Interview() {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const {
    sessionId,
    currentQuestion,
    questionNumber,
    totalQuestions,
    selectedRoleTitle,
    isSubmitting,
    error,
  } = useSelector((state: RootState) => state.session);
  const { isRecording, recordingMode } = useSelector((state: RootState) => state.ui);

  const [textAnswer, setTextAnswer] = useState('');
  const [recordedBlob, setRecordedBlob] = useState<Blob | null>(null);
  const [recordedUrl, setRecordedUrl] = useState<string | null>(null);
  const [evaluation, setEvaluation] = useState<Record<string, unknown> | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);
  const videoRef = useRef<HTMLVideoElement>(null);
  const previewRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  // Redirect if no session
  useEffect(() => {
    if (!sessionId || !currentQuestion) {
      navigate('/upload');
    }
  }, [sessionId, currentQuestion, navigate]);

  async function startRecording() {
    try {
      const constraints =
        recordingMode === 'video'
          ? { audio: true, video: true }
          : { audio: true, video: false };

      const stream = await navigator.mediaDevices.getUserMedia(constraints);
      streamRef.current = stream;

      if (videoRef.current && recordingMode === 'video') {
        videoRef.current.srcObject = stream;
      }

      // Determine MIME type
      const mimeType = MediaRecorder.isTypeSupported('video/webm;codecs=vp9,opus')
        ? 'video/webm;codecs=vp9,opus'
        : MediaRecorder.isTypeSupported('video/webm')
        ? 'video/webm'
        : 'audio/webm';

      const recorder = new MediaRecorder(stream, { mimeType });
      mediaRecorderRef.current = recorder;
      chunksRef.current = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: mimeType });
        setRecordedBlob(blob);
        const url = URL.createObjectURL(blob);
        setRecordedUrl(url);
        if (previewRef.current) {
          previewRef.current.src = url;
        }
        stream.getTracks().forEach((t) => t.stop());
        streamRef.current = null;
        dispatch(setHasRecorded(true));
      };

      recorder.start(200);
      dispatch(setRecording(true));
    } catch (err) {
      dispatch(setError('Could not access camera/microphone. Ensure permissions are granted.'));
    }
  }

  function stopRecording() {
    mediaRecorderRef.current?.stop();
    dispatch(setRecording(false));
  }

  async function handleSubmit() {
    if (!sessionId || !currentQuestion) return;
    dispatch(setSubmitting(true));
    dispatch(setError(null));

    try {
      let audioResult: Record<string, unknown> | undefined;
      let videoResult: Record<string, unknown> | undefined;

      // Parallel analysis if media was recorded
      if (recordedBlob) {
        const analysisPromises: Promise<void>[] = [];

        if (recordingMode === 'audio' || recordingMode === 'video') {
          analysisPromises.push(
            analyzeAudio(sessionId, recordedBlob).then((res) => {
              audioResult = res as unknown as Record<string, unknown>;
            })
          );
        }

        if (recordingMode === 'video') {
          analysisPromises.push(
            analyzeVideo(sessionId, recordedBlob).then((res) => {
              videoResult = res as unknown as Record<string, unknown>;
            })
          );
        }

        await Promise.all(analysisPromises);
      }

      const result = await submitAnswer(
        sessionId,
        textAnswer || undefined,
        audioResult,
        videoResult,
      );

      setEvaluation(result.evaluation);
      dispatch(setAnswerResult(result));

      if (result.is_complete) {
        // Small delay to show evaluation, then navigate
        setTimeout(() => navigate('/feedback'), 2000);
      } else {
        // Show evaluation briefly, then advance
        setTimeout(() => {
          setEvaluation(null);
          setTextAnswer('');
          setRecordedBlob(null);
          setRecordedUrl(null);
          dispatch(setHasRecorded(false));
          if (result.next_question) {
            dispatch(setCurrentQuestion(result.next_question));
          }
        }, 3000);
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Submission failed';
      dispatch(setError(msg));
    } finally {
      dispatch(setSubmitting(false));
    }
  }

  if (!currentQuestion) return null;

  const progress = ((questionNumber - 1) / totalQuestions) * 100;

  const difficultyColor =
    currentQuestion.difficulty === 'hard'
      ? 'text-red-400'
      : currentQuestion.difficulty === 'medium'
      ? 'text-yellow-400'
      : 'text-green-400';

  return (
    <div className="min-h-screen py-8 px-4">
      <div className="max-w-3xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <p className="text-slate-400 text-sm">{selectedRoleTitle} Interview</p>
            <p className="text-white font-semibold">
              Question {questionNumber} of {totalQuestions}
            </p>
          </div>
          <div className="text-right">
            <span className={`text-sm font-medium capitalize ${difficultyColor}`}>
              {currentQuestion.difficulty}
            </span>
            <p className="text-slate-500 text-xs">{currentQuestion.domain}</p>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="w-full bg-slate-800 rounded-full h-2">
          <div
            className="bg-blue-500 h-2 rounded-full transition-all duration-500"
            style={{ width: `${progress}%` }}
          />
        </div>

        {/* Question Card */}
        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <span className="text-xs bg-blue-900/60 text-blue-300 px-2 py-0.5 rounded-full capitalize">
              {currentQuestion.question_type}
            </span>
          </div>
          <p className="text-lg text-white leading-relaxed">{currentQuestion.question}</p>
        </div>

        {/* Evaluation Overlay */}
        {evaluation && (
          <div className="card border-green-800 bg-green-950/20">
            <h3 className="text-green-400 font-semibold mb-3">
              Score: {String(evaluation.overall_score ?? 0)}/10
            </h3>
            {Array.isArray(evaluation.strengths) && (evaluation.strengths as string[]).length > 0 && (
              <div className="mb-2">
                <p className="text-xs text-slate-500 uppercase tracking-wide mb-1">Strengths</p>
                <ul className="space-y-1">
                  {(evaluation.strengths as string[]).map((s, i) => (
                    <li key={i} className="text-green-300 text-sm">+ {s}</li>
                  ))}
                </ul>
              </div>
            )}
            {Array.isArray(evaluation.gaps) && (evaluation.gaps as string[]).length > 0 && (
              <div>
                <p className="text-xs text-slate-500 uppercase tracking-wide mb-1">Gaps</p>
                <ul className="space-y-1">
                  {(evaluation.gaps as string[]).map((g, i) => (
                    <li key={i} className="text-yellow-300 text-sm">! {g}</li>
                  ))}
                </ul>
              </div>
            )}
            <p className="text-slate-300 text-sm mt-3 italic">{String(evaluation.feedback ?? '')}</p>
            <p className="text-slate-500 text-xs mt-2">
              {currentQuestion.is_last ? 'Generating final report...' : 'Loading next question...'}
            </p>
          </div>
        )}

        {!evaluation && (
          <>
            {/* Recording Mode Selector */}
            <div className="flex gap-2">
              {(['text', 'audio', 'video'] as const).map((mode) => (
                <button
                  key={mode}
                  className={`flex-1 py-2 rounded-lg text-sm font-medium capitalize transition-colors
                    ${recordingMode === mode
                      ? 'bg-blue-600 text-white'
                      : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
                    }`}
                  onClick={() => dispatch(setRecordingMode(mode))}
                >
                  {mode === 'text' ? '⌨️ Text' : mode === 'audio' ? '🎤 Audio' : '🎥 Video'}
                </button>
              ))}
            </div>

            {/* Text Answer */}
            {recordingMode === 'text' && (
              <textarea
                className="w-full h-40 bg-slate-800 border border-slate-700 rounded-lg p-4 text-white placeholder-slate-500 resize-none focus:outline-none focus:border-blue-500"
                placeholder="Type your answer here..."
                value={textAnswer}
                onChange={(e) => setTextAnswer(e.target.value)}
              />
            )}

            {/* Audio/Video Recording */}
            {(recordingMode === 'audio' || recordingMode === 'video') && (
              <div className="card space-y-4">
                {recordingMode === 'video' && (
                  <video
                    ref={videoRef}
                    autoPlay
                    muted
                    className="w-full rounded-lg bg-black"
                    style={{ maxHeight: 240 }}
                  />
                )}

                <div className="flex gap-3">
                  {!isRecording ? (
                    <button
                      className="btn-primary flex-1"
                      onClick={startRecording}
                      disabled={!!recordedBlob}
                    >
                      {recordingMode === 'video' ? '🎥 Start Recording' : '🎤 Start Recording'}
                    </button>
                  ) : (
                    <button
                      className="bg-red-600 hover:bg-red-700 text-white font-semibold py-2 px-6 rounded-lg flex-1 transition-colors"
                      onClick={stopRecording}
                    >
                      ⏹ Stop Recording
                    </button>
                  )}
                  {recordedBlob && (
                    <button
                      className="btn-secondary"
                      onClick={() => {
                        setRecordedBlob(null);
                        setRecordedUrl(null);
                        dispatch(setHasRecorded(false));
                      }}
                    >
                      Re-record
                    </button>
                  )}
                </div>

                {isRecording && (
                  <div className="flex items-center gap-2 text-red-400 text-sm">
                    <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></span>
                    Recording...
                  </div>
                )}

                {recordedUrl && (
                  <div>
                    <p className="text-slate-400 text-sm mb-2">Preview:</p>
                    <video
                      ref={previewRef}
                      src={recordedUrl}
                      controls
                      className="w-full rounded-lg bg-black"
                      style={{ maxHeight: 200 }}
                    />
                  </div>
                )}
              </div>
            )}

            {/* Submit */}
            <button
              className="btn-primary w-full py-3"
              onClick={handleSubmit}
              disabled={
                isSubmitting ||
                isRecording ||
                (recordingMode === 'text' && !textAnswer.trim()) ||
                ((recordingMode === 'audio' || recordingMode === 'video') && !recordedBlob)
              }
            >
              {isSubmitting
                ? 'Evaluating...'
                : currentQuestion.is_last
                ? 'Submit Final Answer'
                : 'Submit Answer'}
            </button>
          </>
        )}

        {error && (
          <div className="p-4 bg-red-950/50 border border-red-800 rounded-lg text-red-400 text-sm">
            {error}
          </div>
        )}
      </div>
    </div>
  );
}
