// app/page.tsx
import { CopilotSidebar } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";

export default function Page() {
  return (
    <main>
      <h1>Мое приложение</h1>
      <CopilotSidebar
        labels={{
          title: "Ассистент",
          initial: "Привет! Чем помочь с исследованием?",
        }}
      />
    </main>
  );
}
