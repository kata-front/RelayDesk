"use client";

import { UUID } from "crypto";
import { useEffect, useState } from "react";

interface SupportLogsProps {
  id: UUID;
}

const SupportLogs = ({ id }: SupportLogsProps) => {
  const [logs, setLogs] = useState<string[]>([]);

  useEffect(() => {
    const eventSource = new EventSource(
      `http://127.0.0.1:8000/tickets/stream/${id}`
    );

    eventSource.onmessage = (event) => {
      setLogs(prev => [...prev, event.data]);
    };

    return () => {
      eventSource.close();
    };
  }, [id]);

  return <div className="mt-5 border-t border-gray-300 pt-5">
    <h3>Logs</h3>
    <div className="bg-gray-100 p-2.5 min-h-25 max-h-75 overflow-y-auto font-mono text-xs">
      {logs.length === 0 ? <p>Waiting for logs...</p> : logs.map((log, i) => (
        <div key={i}>{log}</div>
      ))}
    </div>
  </div>;
};

export default SupportLogs;
