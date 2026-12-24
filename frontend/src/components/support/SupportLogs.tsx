"use client";

import { UUID } from "crypto";
import { useEffect } from "react";

interface SupportLogsProps {
  id: UUID;
}

const SupportLogs = ({ id }: SupportLogsProps) => {
  useEffect(() => {
    const eventSource = new EventSource(
      `http://127.0.0.1:8000/tickets/stream/${id}`
    );

    eventSource.onmessage = (event) => {
      console.log(event.data);
    };

    return () => {
      eventSource.close();
    };
  }, [id]);

  return <div>
    
  </div>;
};

export default SupportLogs;
