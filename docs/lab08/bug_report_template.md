## BUG-1: Input placeholder implies only broad handbook keyword lookups

**Found by:** External Lab 7 usability tester
**Severity:** Minor
**Where:** Streamlit UI chat input

### Steps to reproduce on the Lab 7 baseline

1. Open the Streamlit app.
2. Read the chat input placeholder before asking whether 118 credits is enough for thesis registration.

### Expected

The chat input placeholder signals that students can ask specific eligibility and administrative questions (such as thesis credit requirements or student card reissue).

### Actual

The baseline placeholder displayed: `"Ask about fees, offices or the handbook…"`. The tester hesitated and typed single keywords (`"handbook"`, `"thesis"`) instead of a specific condition-checking question.

### Evidence and cause

The first observation in [Lab 7 user testing](../lab07/user_test_observations.md) records the misunderstanding. The generic phrase `"the handbook"` suggested broad keyword search rather than specific question answering.

### Mitigation and regression test

Keep the existing [Lab 7 fix](https://github.com/Quaandang183/assistant_core_lab/commit/6e033098f8608d4eaf93a4df22808fc0388430cd): update the `st.chat_input` placeholder to `"Ask about thesis credit requirements, student card reissue, fees, or offices…"`. The test `test_chat_input_placeholder_guides_specific_questions` checks the rendered chat input placeholder.

### Verification

- Old placeholder restored temporarily (`"Ask about fees, offices or the handbook…"`): FAIL (`AssertionError: assert 'the handbook' not in 'ask about fees, offices or the handbook…'`).
- Lab 7 fix restored: PASS.

---

## BUG-2: Example prompts are hidden inside the collapsible sidebar on startup

**Found by:** External Lab 7 usability tester
**Severity:** Minor
**Where:** Streamlit UI main screen

### Steps to reproduce on the Lab 7 baseline

1. Open the Streamlit app in a narrow browser window where `st.sidebar` collapses automatically.
2. Look at the main chat area on startup for example questions about administrative procedures like reissuing a student ID card.

### Expected

Clickable quick-start example prompts are visible in the main chat area on startup and submit the chosen question when clicked.

### Actual

On the Lab 7 baseline, example prompt buttons only appeared inside `st.sidebar`, so no clickable example prompts were visible in the main chat area (`app.main.button` was empty).

### Evidence and cause

The second observation in [Lab 7 user testing](../lab07/user_test_observations.md) records that placing `EXAMPLES` exclusively inside `st.sidebar` hid them when the sidebar collapsed on smaller screens.

### Mitigation and regression test

Keep the existing [Lab 7 fix](https://github.com/Quaandang183/assistant_core_lab/commit/6e033098f8608d4eaf93a4df22808fc0388430cd): render `"Suggested questions:"` with two clickable quick-start buttons (`"Can I register for a thesis with 118 credits?"` and `"Where can I get my student ID card reissued?"`) in the main chat area on startup. The test `test_main_screen_displays_clickable_quick_start_prompts` verifies that the buttons render in the main area and submit the prompt when clicked.

### Verification

- Main-screen quick-start prompts removed temporarily: FAIL (`assert 0 >= 2` on `app.main.button`).
- Lab 7 fix restored: PASS.
- Together with the existing regression and UI tests: 11 passed.

---

## BUG-3: Sidebar guidance points student card requests to the wrong office

**Found by:** External Lab 7 usability tester
**Severity:** Minor
**Where:** Streamlit UI sidebar

### Steps to reproduce on the Lab 7 baseline

1. Open the Streamlit app and expand the sidebar.
2. Look for help with reissuing a student ID card and read the general AI disclaimer.

### Expected

The disclaimer explains how to verify the answer without naming one office as the contact for every question.

### Actual

The sidebar displayed: "This is an AI assistant. Check important decisions with the Training Office." The tester took this as guidance to contact the Training Office about card reissue.

### Evidence and cause

The third observation in [Lab 7 user testing](../lab07/user_test_observations.md) records the misunderstanding. The sidebar hardcoded one office in a disclaimer displayed before the assistant knew the student's question.

### Mitigation and regression test

Keep the existing [Lab 7 fix](https://github.com/Quaandang183/assistant_core_lab/commit/e0983cc18eacc7a7c19ed9f14a1b7e99ef005823): recommend confirming with the office named in the answer or with an academic advisor. Keep any question-specific guidance in the response itself. The test `test_sidebar_guidance_does_not_route_all_requests_to_training_office` checks the sidebar as rendered.

### Verification

- Old disclaimer restored temporarily: FAIL because the rendered sidebar still names the Training Office.
- Lab 7 fix restored: PASS.
- Together with the existing UI tests: 9 passed.
