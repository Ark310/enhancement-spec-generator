# spec-generator

Claude Code plugin that turns a brain dump into a Contoso enhancement specification document.

Invoke with `/spec` inside Claude Code. The skill conducts a hybrid interview (brain dump → strict section-by-section confirmation) and emits a `.docx` matching the Contoso Specification Document Template.

See `docs/superpowers/specs/2026-05-25-spec-generator-design.md` for the design spec.

## Install

From inside Claude Code:
```
/plugin install spec-generator
```

After install, invoke `/spec` to start the interview.

## Updating
Only the plugin owner (abdulraqeebkhatri310@gmail.com) can publish. Team members receive updates automatically on the next plugin sync.

## Distribution
Published to the Contoso enterprise plugin marketplace. Only the plugin owner can publish new versions; team members install and consume.

## Local development
Tests run with pytest from `spec-generator/skills/spec-generator/scripts/`:
```
pytest scripts/test_validate_spec.py -v
pytest scripts/test_fill_spec.py -v
```
