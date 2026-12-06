# Lab 9 — deployment evidence

Windows PowerShell run, 5 December 2026. The tester reported commit
[`6a6c19f`](https://github.com/Quaandang183/assistant_core_lab/commit/6a6c19fae8314f344e4b21a4aea5a6fc76516d01)
on `TV3`, whose files matched `main` at `87c998a`. [All screenshots](https://drive.google.com/drive/folders/1s-d-D7WpYABCkJpE5C9JnQADN0RdrMJ3).

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | Build finished **25/25** in **118.9 s** on Windows; both images built and both containers started. [Build screenshot](https://drive.google.com/file/d/1jf-hTO1mx1Ehx2q194drtxuD9SRY2r54/view?usp=drivesdk) · [Startup screenshot](https://drive.google.com/file/d/1tR_OP2D8qIDwEPVCuWKNOZKgQzOuiIAB/view?usp=drivesdk) |
| `docker compose ps` shows api healthy | API **healthy** on port 8000; UI **up** on port 8501. API logs show `GET /health` → **200 OK**. [Compose status](https://drive.google.com/file/d/1HmMa4QYDjiXsxgUCkcHPCumuF7M7ZBO1/view?usp=drivesdk) · [Health log](https://drive.google.com/file/d/1tR_OP2D8qIDwEPVCuWKNOZKgQzOuiIAB/view?usp=drivesdk) |
| UI answers a question inside containers | Asked “Can I register for a thesis with 118 credits?” The UI reported a minimum of 120 credits and GPA 2.0, citing `H26#5.3`. The API logged chat **200 OK** and feedback **201 Created**. [UI answer](https://drive.google.com/file/d/1fa5y4oTfKUlSmSuMActIOuY2r4BrrMvE/view?usp=drivesdk) · [API logs](https://drive.google.com/file/d/1xJ0si_IjMymLMa47AcIW1hEKvnYQgUsf/view?usp=drivesdk) |
| CI green on the last PR | [CI run #10](https://github.com/Quaandang183/assistant_core_lab/actions/runs/47489271905) passed `test` and `docker` on the matching `main` commit `87c998a` after PR #91. This is a `main` run, not a separate run for PR #92. |
| image tags used for this release (e.g. 0.9) | API: `study-assistant-api:0.9`; UI: `assistant_core_lab-ui:latest`. [Build and image tags](https://drive.google.com/file/d/1tR_OP2D8qIDwEPVCuWKNOZKgQzOuiIAB/view?usp=drivesdk) |
| where the secrets live (not in the repo!) | Local `.env`, read at runtime and excluded by `.gitignore` and `.dockerignore`. |
| (if deployed) public / staging URL | [Render staging API /health](https://fit-study-assistant-lab09-staging.onrender.com/health) — **HTTP 200 OK**, `{"status":"ok","version":"1.0.0"}`. Verified on 6 December 2026 at 13:21 (UTC+7). Docker deployment from `main` at `87c998a` on Render Free. |

The staging URL exposes the API; the Streamlit test above was performed
locally via Docker Compose. The free staging instance may take time to wake
after inactivity. The local `.env` was not uploaded to Render.
