# Contributing to DocMind

Thank you for helping improve DocMind.

## Before opening a pull request

1. Open an issue describing the problem or proposed feature, especially for larger changes.
2. Fork the repository or create a feature branch.
3. Make a focused change with a clear commit message.
4. Run the syntax check:

```bash
python -m compileall -q app.py utils
```

5. If changing runtime behavior, add or update relevant tests and describe how you manually verified the change.
6. Open a pull request that explains the motivation, changes, and any remaining limitations.

## Security and privacy

- Never commit API keys, `.env` files, credentials, or user-uploaded documents.
- Do not upload private or sensitive PDFs while testing shared infrastructure.
- Please avoid publishing working exploit details for discovered security issues. Contact the maintainer privately through the GitHub profile first.

## Pull request checklist

- [ ] Changes are scoped to the issue.
- [ ] Python syntax checks pass.
- [ ] Documentation reflects actual code behavior.
- [ ] No secrets or personal documents were committed.
- [ ] Screenshots are provided for UI changes.
