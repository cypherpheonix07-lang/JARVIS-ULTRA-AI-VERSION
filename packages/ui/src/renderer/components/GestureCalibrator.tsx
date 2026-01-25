import React, { useRef, useState } from "react";
import { apiFetch } from "../utils/api";

export default function GestureCalibrator() {
  const [status, setStatus] = useState("idle");
  const [name, setName] = useState("wave");
  const mediaRef = useRef<MediaRecorder | null>(null);

  const startRecord = async () => {
    setStatus("recording");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      const recorder = new MediaRecorder(stream);
      const chunks: Blob[] = [];
      recorder.ondataavailable = (e) => chunks.push(e.data);
      recorder.onstop = async () => {
        const blob = new Blob(chunks, { type: "video/webm" });
        const fd = new FormData();
        fd.append("file", blob, `${name}.webm`);
        fd.append("name", name);
        setStatus("uploading");
        
        const { ok } = await apiFetch(`/api/gesture/upload?name=${encodeURIComponent(name)}`, {
          method: "POST",
          body: fd
        });

        if (ok) setStatus("uploaded");
        else setStatus("error");
        
        stream.getTracks().forEach(t => t.stop());
      };
      recorder.start();
      mediaRef.current = recorder;
      setTimeout(() => {
        if (recorder.state === "recording") {
            recorder.stop();
        }
      }, 3000); // 3s
    } catch (e) {
      console.error(e);
      setStatus("error");
    }
  };

  return (
    <div className="gesture-visualizer">
      <h3>Gesture Calibrator</h3>
      <div className="mb-12">
        <label>
          Gesture Name: 
          <input 
            value={name} 
            onChange={(e)=>setName(e.target.value)} 
            className="gesture-calibrate-label" 
          />
        </label>
      </div>
      <div className="camera-viewport">
          {status === "recording" ? "RECORDING..." : (status === "idle" ? "READY" : status.toUpperCase())}
      </div>
      <div className="actions">
        <button onClick={startRecord} disabled={status === "recording"}>
            {status === "recording" ? "Recording..." : "Record 3s Sample"}
        </button>
      </div>
      <div className="mt-8 font-11 opacity-70">
        Tip: Perform the gesture clearly within the camera frame.
      </div>
    </div>
  );
}
