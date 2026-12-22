// app/confirm-send.tsx
"use client";

import { useLangGraphInterrupt } from "@copilotkit/react-core";

export function ConfirmSend() {
  useLangGraphInterrupt({
    render: ({ event, resolve }) => (
      <div className="confirm-box">
        <p>{event.value.question}</p>
        <pre>{event.value.draft}</pre>
        <button onClick={() => resolve("approve")}>Отправить</button>
        <button onClick={() => resolve("reject")}>Отменить</button>
      </div>
    ),
  });

  return null;
}
