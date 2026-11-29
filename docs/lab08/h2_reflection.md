# Lab 8 — H2: reading

One attack I had not thought of: a number written with a minus sign ("-5 credits") or as a word ("two retakes") makes the fee tool compute a wrong total without any error, so the attack is on the data, not on the AI. Our layers that stop it are the input checks in `parse_credits` and `tuition()` (fees are computed only by code, never by the model).

For prompt injection the first layer is the pattern guard, then the "answer only from sources" prompt and the grounding check, but pattern lists are never complete, so we keep the red-team suite in CI.
