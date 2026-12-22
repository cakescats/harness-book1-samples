# harness-book1-samples

Примеры кода из книги об ИИ-агентах. Код уже содержит все правки, внесенные перед печатью.

## Как устроены имена

`название-глава-страница.расширение`, например `swarm-3.4-518.py`: глава 3.4, начало на странице 518.

Главы в книге не пронумерованы, поэтому номер составлен так: часть книги, точка, порядковый номер главы в этой части по оглавлению. `2.0` — вводный раздел части 2, до первой главы.

## Как запускать

- Это учебные примеры: они показывают идею и не готовы для продакшна.
- Часть файлов — фрагменты, которые в книге дополняют соседние листинги. Отдельно они не запускаются.
- Без ключей и доступа к моделям работают, например, `swarm-3.4-518.py --offline`, `multi_agent_system-3.4-502.py`, `eval_framework-3.6-569.py`, `agent_runtime-3.3-401.py`.
- Остальным нужны ключи в переменных окружения: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` или `DEEPSEEK_API_KEY`.
- `vulnerable_calculator-3.1-357.py` уязвим намеренно: это пример атаки. Не запускайте его на чужих данных.
- `check_dangerous_command-1.1-203.sh` ловит только несколько точных шаблонов и не заменяет настоящую защиту.

### Пример с CopilotKit (с. 107–116)

В проекте файлам нужны другие имена:

| Файл | Куда положить |
|---|---|
| `research_agent_graph-1.1-107.py` + `confirm_node-1.1-112.py` | `agent.py` |
| `main-1.1-114.py` | `main.py` |
| `langgraph-1.1-109.json` | `langgraph.json` |
| `layout-1.1-109.tsx` | `app/layout.tsx` |
| `page_with_confirm-1.1-113.tsx` | `app/page.tsx` |
| `research_panel-1.1-110.tsx` | `app/research-panel.tsx` |
| `confirm_send-1.1-112.tsx` | `app/confirm-send.tsx` |
| `route-1.1-115.ts` | `app/api/copilotkit/route.ts` |
| `env_example-1.1-114.env` | `.env` |

Функции `run_search`, `llm_summarize` и `llm_extract_points` в `agent.py` нужно написать самостоятельно: в книге они только названы.

## Содержание

### 1.1. Агентные системы: введение

| Файл | Страницы |
|---|---|
| [sprint_contract-1.1-90.md](sprint_contract-1.1-90.md) | 90–91 |
| [base_harness-1.1-95.py](base_harness-1.1-95.py) | 95–98 |
| [observation_truncation-1.1-100.py](observation_truncation-1.1-100.py) | 100–101 |
| [intent_anchor_window-1.1-101.py](intent_anchor_window-1.1-101.py) | 101–102 |
| [production_harness-1.1-102.py](production_harness-1.1-102.py) | 102–104 |
| [research_agent_graph-1.1-107.py](research_agent_graph-1.1-107.py) | 107–108 |
| [langgraph_dev-1.1-109.sh](langgraph_dev-1.1-109.sh) | 109 |
| [langgraph-1.1-109.json](langgraph-1.1-109.json) | 109 |
| [layout-1.1-109.tsx](layout-1.1-109.tsx) | 109–110 |
| [page-1.1-110.tsx](page-1.1-110.tsx) | 110 |
| [research_panel-1.1-110.tsx](research_panel-1.1-110.tsx) | 110–111 |
| [confirm_node-1.1-112.py](confirm_node-1.1-112.py) | 112 |
| [confirm_send-1.1-112.tsx](confirm_send-1.1-112.tsx) | 112–113 |
| [page_with_confirm-1.1-113.tsx](page_with_confirm-1.1-113.tsx) | 113–114 |
| [env_example-1.1-114.env](env_example-1.1-114.env) | 114 |
| [run_agent-1.1-114.sh](run_agent-1.1-114.sh) | 114 |
| [main-1.1-114.py](main-1.1-114.py) | 114–115 |
| [route-1.1-115.ts](route-1.1-115.ts) | 115 |
| [multi_agent_layout-1.1-116.tsx](multi_agent_layout-1.1-116.tsx) | 116 |
| [multi_agent_main-1.1-116.py](multi_agent_main-1.1-116.py) | 116 |
| [openclaw_quickstart-1.1-122.sh](openclaw_quickstart-1.1-122.sh) | 122 |
| [openclaw_install-1.1-126.sh](openclaw_install-1.1-126.sh) | 126 |
| [openclaw_status-1.1-126.sh](openclaw_status-1.1-126.sh) | 126 |
| [openclaw_config_edit-1.1-127.sh](openclaw_config_edit-1.1-127.sh) | 127 |
| [openclaw-1.1-127.json](openclaw-1.1-127.json) | 127 |
| [openclaw_restart-1.1-127.sh](openclaw_restart-1.1-127.sh) | 127 |
| [devops_soul-1.1-128.md](devops_soul-1.1-128.md) | 128 |
| [docker_skill-1.1-129.md](docker_skill-1.1-129.md) | 129–130 |
| [openclaw_skills_list-1.1-130.sh](openclaw_skills_list-1.1-130.sh) | 130 |
| [docker_skill_output-1.1-130.txt](docker_skill_output-1.1-130.txt) | 130 |
| [hermes_setup-1.1-135.sh](hermes_setup-1.1-135.sh) | 135 |
| [codeguard_soul-1.1-135.md](codeguard_soul-1.1-135.md) | 135–136 |
| [security_alert_skill-1.1-136.md](security_alert_skill-1.1-136.md) | 136–137 |
| [hermes_tools-1.1-138.sh](hermes_tools-1.1-138.sh) | 138 |
| [hermes_run-1.1-138.sh](hermes_run-1.1-138.sh) | 138 |
| [loop_guard_proxy-1.1-146.py](loop_guard_proxy-1.1-146.py) | 146–149 |
| [agents_md_bad_example-1.1-150.md](agents_md_bad_example-1.1-150.md) | 150–151 |
| [session_exit_checklist-1.1-153.md](session_exit_checklist-1.1-153.md) | 153 |
| [context7_flow-1.1-155.txt](context7_flow-1.1-155.txt) | 155 |
| [codex_slash_commands-1.1-170.txt](codex_slash_commands-1.1-170.txt) | 170–172 |
| [arch_check-1.1-174.sh](arch_check-1.1-174.sh) | 174 |
| [arch_check_error-1.1-175.txt](arch_check_error-1.1-175.txt) | 175 |
| [project_docs_tree-1.1-175.txt](project_docs_tree-1.1-175.txt) | 175 |
| [architecture_rules-1.1-175.md](architecture_rules-1.1-175.md) | 175–176 |
| [claude_code_install-1.1-180.sh](claude_code_install-1.1-180.sh) | 180 |
| [claude_md-1.1-181.md](claude_md-1.1-181.md) | 181 |
| [claude_task-1.1-181.sh](claude_task-1.1-181.sh) | 181 |
| [gemini_long_context-1.1-182.md](gemini_long_context-1.1-182.md) | 182–184 |
| [codex_subagents_tree-1.1-185.txt](codex_subagents_tree-1.1-185.txt) | 185 |
| [harness_files_tree-1.1-189.txt](harness_files_tree-1.1-189.txt) | 189 |
| [agents_md-1.1-189.md](agents_md-1.1-189.md) | 189–190 |
| [feature_item-1.1-190.json](feature_item-1.1-190.json) | 190–191 |
| [progress-1.1-191.md](progress-1.1-191.md) | 191 |
| [init-1.1-191.sh](init-1.1-191.sh) | 191–192 |
| [feature_list_schema-1.1-192.json](feature_list_schema-1.1-192.json) | 192–193 |
| [session_handoff-1.1-193.md](session_handoff-1.1-193.md) | 193–194 |
| [work_rules-1.1-195.md](work_rules-1.1-195.md) | 195 |
| [feature_verification-1.1-196.txt](feature_verification-1.1-196.txt) | 196 |
| [feature_list-1.1-197.json](feature_list-1.1-197.json) | 197–198 |
| [wip_rules-1.1-198.md](wip_rules-1.1-198.md) | 198–199 |
| [check_wip-1.1-199.sh](check_wip-1.1-199.sh) | 199–200 |
| [wip_ok-1.1-200.json](wip_ok-1.1-200.json) | 200 |
| [check_wip_run-1.1-200.sh](check_wip_run-1.1-200.sh) | 200 |
| [wip_ok_output-1.1-200.txt](wip_ok_output-1.1-200.txt) | 200 |
| [wip_violation-1.1-200.json](wip_violation-1.1-200.json) | 200–201 |
| [wip_violation_output-1.1-201.txt](wip_violation_output-1.1-201.txt) | 201 |
| [feature_status-1.1-201.txt](feature_status-1.1-201.txt) | 201 |
| [claude_hooks_settings-1.1-203.json](claude_hooks_settings-1.1-203.json) | 203 |
| [check_dangerous_command-1.1-203.sh](check_dangerous_command-1.1-203.sh) | 203–204 |
| [claude_permissions-1.1-204.json](claude_permissions-1.1-204.json) | 204–205 |
| [opencode_code_reviewer-1.1-207.json](opencode_code_reviewer-1.1-207.json) | 207–208 |
| [opencode_backend_dev-1.1-208.json](opencode_backend_dev-1.1-208.json) | 208–209 |
| [opencode_plan_agent-1.1-210.json](opencode_plan_agent-1.1-210.json) | 210–211 |
| [opencode_bash_permissions-1.1-211.json](opencode_bash_permissions-1.1-211.json) | 211 |
| [claude_swarm_rules-1.1-223.md](claude_swarm_rules-1.1-223.md) | 223–224 |
| [claude_researcher_agent-1.1-224.md](claude_researcher_agent-1.1-224.md) | 224 |
| [opencode_researcher_agent-1.1-224.md](opencode_researcher_agent-1.1-224.md) | 224–225 |
| [codex_researcher_agent-1.1-225.toml](codex_researcher_agent-1.1-225.toml) | 225 |
| [claude_parallel_run-1.1-225.sh](claude_parallel_run-1.1-225.sh) | 225–226 |
| [paperclip_onboard-1.1-229.sh](paperclip_onboard-1.1-229.sh) | 229 |
| [paperclip_from_source-1.1-229.sh](paperclip_from_source-1.1-229.sh) | 229 |
| [paperclip_employee-1.1-230.txt](paperclip_employee-1.1-230.txt) | 230 |
| [paperclip_company-1.1-230.yaml](paperclip_company-1.1-230.yaml) | 230–231 |
| [paperclip_requirements-1.1-232.txt](paperclip_requirements-1.1-232.txt) | 232 |
| [paperclip_hierarchy-1.1-233.txt](paperclip_hierarchy-1.1-233.txt) | 233 |
| [paperclip_org_tree-1.1-234.txt](paperclip_org_tree-1.1-234.txt) | 234 |
| [paperclip_task-1.1-235.txt](paperclip_task-1.1-235.txt) | 235 |
| [paperclip_workflow-1.1-236.txt](paperclip_workflow-1.1-236.txt) | 236 |

### 1.4. Свой сервер вместо чужого облака

| Файл | Страницы |
|---|---|
| [qwfnfer_setup-1.4-256.sh](qwfnfer_setup-1.4-256.sh) | 256 |
| [opencode_qwfn-1.4-257.json](opencode_qwfn-1.4-257.json) | 257 |
| [claude_code_local_model-1.4-257.sh](claude_code_local_model-1.4-257.sh) | 257 |

### 2.0. Концепция языковых моделей и архитектуры «Трансформер» (вводный раздел части 2)

| Файл | Страницы |
|---|---|
| [nano_gpt-2.0-268.py](nano_gpt-2.0-268.py) | 268–273 |
| [tool_calling_loop-2.0-278.py](tool_calling_loop-2.0-278.py) | 278–281 |

### 2.2. От устройства трансформера к паттерну ReAct и бизнес-реалиям

| Файл | Страницы |
|---|---|
| [react_claude-2.2-290.py](react_claude-2.2-290.py) | 290–292 |

### 2.3. Контекст и проблема его сохранения

| Файл | Страницы |
|---|---|
| [context_manager-2.3-297.py](context_manager-2.3-297.py) | 297–300 |
| [summary_memory-2.3-302.py](summary_memory-2.3-302.py) | 302–305 |
| [agentic_rag-2.3-311.py](agentic_rag-2.3-311.py) | 311–313 |

### 2.4. RAG на документах компании

| Файл | Страницы |
|---|---|
| [llamaindex_rag-2.4-317.py](llamaindex_rag-2.4-317.py) | 317–318 |
| [langchain_rag-2.4-318.py](langchain_rag-2.4-318.py) | 318–319 |

### 2.15. OCR через мультимодальную LLM на примере DeepSeek-V4.1-Flash

| Файл | Страницы |
|---|---|
| [deepseek_thinking-2.15-341.sh](deepseek_thinking-2.15-341.sh) | 341–342 |

### 3.1. Архитектуры Агентов и их проблемы

| Файл | Страницы |
|---|---|
| [react_agent-3.1-347.py](react_agent-3.1-347.py) | 347–350 |
| [plan_and_execute-3.1-351.py](plan_and_execute-3.1-351.py) | 351–355 |
| [vulnerable_calculator-3.1-357.py](vulnerable_calculator-3.1-357.py) | 357 |
| [injection_trace-3.1-357.txt](injection_trace-3.1-357.txt) | 357 |
| [safe_memory_manager-3.1-360.py](safe_memory_manager-3.1-360.py) | 360–363 |

### 3.3. Agent Runtime: восстановление после сбоев

| Файл | Страницы |
|---|---|
| [agent_step_lifecycle-3.3-371.py](agent_step_lifecycle-3.3-371.py) | 371–373 |
| [retry_idempotency-3.3-376.py](retry_idempotency-3.3-376.py) | 376–378 |
| [compensation_rollback-3.3-381.py](compensation_rollback-3.3-381.py) | 381–384 |
| [step_timeout-3.3-387.py](step_timeout-3.3-387.py) | 387–388 |
| [loop_detection-3.3-391.py](loop_detection-3.3-391.py) | 391–394 |
| [session_scheduler-3.3-397.py](session_scheduler-3.3-397.py) | 397–399 |
| [agent_runtime-3.3-401.py](agent_runtime-3.3-401.py) | 401–407 |

### 3.4. Агенты и Агентные системы

| Файл | Страницы |
|---|---|
| [evaluator_optimizer_graph-3.4-424.py](evaluator_optimizer_graph-3.4-424.py) | 424–427 |
| [prompt_react_min-3.4-430.md](prompt_react_min-3.4-430.md) | 430 |
| [domain_agent-3.4-434.py](domain_agent-3.4-434.py) | 434–435 |
| [support_agents-3.4-437.py](support_agents-3.4-437.py) | 437–439 |
| [dual_model_guard-3.4-442.py](dual_model_guard-3.4-442.py) | 442–446 |
| [tool_registry-3.4-449.py](tool_registry-3.4-449.py) | 449–452 |
| [tool_registry_demo-3.4-452.py](tool_registry_demo-3.4-452.py) | 452–453 |
| [prompt_sandbox_runner-3.4-454.md](prompt_sandbox_runner-3.4-454.md) | 454–455 |
| [self_reflection-3.4-459.py](self_reflection-3.4-459.py) | 459–461 |
| [skill_router-3.4-463.py](skill_router-3.4-463.py) | 463–467 |
| [safe_orchestrator-3.4-469.py](safe_orchestrator-3.4-469.py) | 469–472 |
| [mcp_config-3.4-476.json](mcp_config-3.4-476.json) | 476 |
| [mcp_server-3.4-477.py](mcp_server-3.4-477.py) | 477–478 |
| [prompt_mcp_audit-3.4-479.md](prompt_mcp_audit-3.4-479.md) | 479–480 |
| [mcp_harness-3.4-480.py](mcp_harness-3.4-480.py) | 480–482 |
| [lsp_messages-3.4-484.txt](lsp_messages-3.4-484.txt) | 484–485 |
| [lsp_diagnostics-3.4-485.txt](lsp_diagnostics-3.4-485.txt) | 485 |
| [lsp_server-3.4-485.py](lsp_server-3.4-485.py) | 485–487 |
| [acp_session-3.4-490.txt](acp_session-3.4-490.txt) | 490–491 |
| [acp_prompt-3.4-491.txt](acp_prompt-3.4-491.txt) | 491–492 |
| [acp_read_file-3.4-493.txt](acp_read_file-3.4-493.txt) | 493 |
| [acp_content_blocks-3.4-494.json](acp_content_blocks-3.4-494.json) | 494 |
| [acp_echo_agent-3.4-495.py](acp_echo_agent-3.4-495.py) | 495–497 |
| [multi_agent_system-3.4-502.py](multi_agent_system-3.4-502.py) | 502–506 |
| [supervisor_worker-3.4-506.py](supervisor_worker-3.4-506.py) | 506–510 |
| [swarm-3.4-518.py](swarm-3.4-518.py) | 518–524 |
| [langchain_agent-3.4-526.py](langchain_agent-3.4-526.py) | 526 |
| [langgraph_swarm-3.4-527.py](langgraph_swarm-3.4-527.py) | 527–529 |
| [subagent_as_tool-3.4-529.py](subagent_as_tool-3.4-529.py) | 529–530 |
| [deep_agent-3.4-530.py](deep_agent-3.4-530.py) | 530–531 |
| [ms_agent-3.4-532.py](ms_agent-3.4-532.py) | 532 |
| [ms_concurrent-3.4-532.py](ms_concurrent-3.4-532.py) | 532–533 |
| [ms_handoff-3.4-534.py](ms_handoff-3.4-534.py) | 534–535 |
| [message_broker-3.4-539.py](message_broker-3.4-539.py) | 539–541 |

### 3.5. Мультимодальные ИИ-агенты

| Файл | Страницы |
|---|---|
| [vision_agent-3.5-544.py](vision_agent-3.5-544.py) | 544–546 |
| [prompt_image_guard-3.5-550.md](prompt_image_guard-3.5-550.md) | 550–551 |

### 3.6. Концепция Human-in-the-Loop (HITL) и ее необходимость

| Файл | Страницы |
|---|---|
| [hitl-3.6-556.py](hitl-3.6-556.py) | 556–561 |
| [langfuse_tracing-3.6-566.py](langfuse_tracing-3.6-566.py) | 566–567 |
| [eval_framework-3.6-569.py](eval_framework-3.6-569.py) | 569–573 |
| [async_agent_checkpoint-3.6-576.py](async_agent_checkpoint-3.6-576.py) | 576–580 |
