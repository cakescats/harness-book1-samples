// app/page.tsx
import { CopilotSidebar } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";
import { ResearchPanel } from "./research-panel";
import { ConfirmSend } from "./confirm-send";

export default function Page() {
  return (
    <main>
      <h1>Мое приложение</h1>
      <ResearchPanel />
      <ConfirmSend />
      <CopilotSidebar
        labels={{
          title: "Ассистент",
          initial: "Привет! Чем помочь с исследованием?",
        }}
      />
    </main>
  );
}
