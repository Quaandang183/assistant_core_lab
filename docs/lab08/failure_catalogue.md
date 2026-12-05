# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | Input placeholder implied broad topic lookups instead of specific questions | UI | Lab 7 usability tester | Minor | Updated chat input placeholder to list thesis credit requirements and student card reissue | `test_chat_input_placeholder_guides_specific_questions` |
| 2 | Example prompts hidden inside collapsible sidebar on narrow screens | UI | Lab 7 usability tester | Minor | Added clickable quick-start suggested questions in the main chat area on startup | `test_main_screen_displays_clickable_quick_start_prompts` |
| 3 | Sidebar disclaimer implied the Training Office handles student card reissue | UI | Lab 7 usability tester | Minor | Confirm with the office named in the answer or an academic advisor | `test_sidebar_guidance_does_not_route_all_requests_to_training_office` |

At least **3 mitigations** must be implemented and tested.
