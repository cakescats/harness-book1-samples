// app/research-panel.tsx
"use client";

import { useCoAgent } from "@copilotkit/react-core";

interface ResearchState {
  query: string;
  summary: string;
  key_points: string[];
}

export function ResearchPanel() {
  const { state, setState } = useCoAgent<ResearchState>({
    name: "research_agent",
    initialState: { query: "", summary: "", key_points: [] },
  });

  return (
    <div>
      <input
        value={state.query}
        onChange={(e) => setState({ ...state, query: e.target.value })}
        placeholder="Что исследовать?"
      />
      <p>Резюме: {state.summary}</p>
      <ul>
        {state.key_points?.map((point, i) => (
          <li key={i}>{point}</li>
        ))}
      </ul>
    </div>
  );
}
