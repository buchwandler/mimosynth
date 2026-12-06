# Release checklist

- Run the full CI matrix, compileall, pytest, Ruff, Mypy, `python docs/make.py html`, `python docs/make.py linkcheck`, build, twine, artifact checker and isolated wheel smoke; verify `mimosynth/py.typed` is in the wheel.
- Build from a clean intended Git tag and confirm the release tag matches distribution metadata. Do not rely on the VCS-less fallback version.
- Before tagging, run an opt-in live pay-as-you-go preset smoke with `Chloe` and confirm nonempty mono float32 audio at 24000 Hz and no credential leaks. Also smoke clone and design when possible, using reference audio with permission.
  Run `MIMOSYNTH_LIVE_SMOKE=1 python -m pytest -m slow tests/test_live_smoke.py` with pay-as-you-go credentials configured. This sends a billable request.
- For the integration release, run a live VoiceRender end-to-end render and verify its profile and bundle contain no credentials.
- Do not publish if any required release gate is missing or fails.
