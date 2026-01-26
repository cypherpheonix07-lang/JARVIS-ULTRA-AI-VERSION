import React, { useEffect, useState } from "react";
import { WS_URL, BACKEND_URL } from "../utils/api";

export default function ConfirmPanel() {
  const [pending, setPending] = useState<any | null>(null);

  useEffect(() => {
    const ws = new WebSocket(WS_URL);
    ws.onmessage = (e) => {
      try {
        const j = JSON.parse(e.data);
        if (j.evt === 'action_pending') {
          setPending(j);
        }
      } catch (err) {
        console.error("Failed to parse WebSocket message in ConfirmPanel:", err);
      }
    };
    return () => ws.close();
  }, []);

  const doConfirm = async (ok: boolean) => {
    if (!pending) return;
    try {
      const response = await fetch(`${BACKEND_URL}/action/confirm`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: pending.id, confirm: ok })
      });
      if (!response.ok) {
        console.error("Failed to confirm action:", await response.text());
      }
    } catch (err) {
      console.error("Network error during action confirmation:", err);
    }
    setPending(null);
  };

  if (!pending) return null;

  return (
    <div className="confirm-panel-overlay">
      <div className="confirm-panel">
        <div className="confirm-header">ACTION_REQUIRED</div>
        <div className="confirm-body">
          <div className="confirm-prompt">{pending.prompt}</div>
          <div className="confirm-action-name">{pending.action.action}</div>
        </div>
        <div className="confirm-footer">
          <button className="confirm-btn yes" onClick={() => doConfirm(true)}>CONFIRM</button>
          <button className="confirm-btn no" onClick={() => doConfirm(false)}>ABORT</button>
        </div>
      </div>
    </div>
  );
}
