CIPHERX - ABSUM FINALIZATION PATCH

This patch updates the existing CipherX project.

Changes:
- Removes Hybrid Encryption, Key Vault and Security Lab from dashboard navigation.
- Adds Password Strength Checker.
- Adds Secure Password Generator.
- Adds File Analyzer with SHA-256 integrity verification.
- Adds About Project page with the exact attribution: PROJECT BY ABSUM.
- Fixes the Settings page being instantiated twice.
- Adds tests for the new backend features.
- Adds requirements.txt.

Important:
- Extract these files over the existing CipherX project folder.
- This patch does not contain or replace your data folder, SQLite database, keys folder, TOTP master key, output files, sample files or virtual environment.
- Old RSA/Hybrid backend source files are left in place but are no longer linked from the application dashboard. This preserves rollback compatibility and existing backend tests.
- Do not delete your data, keys or database folders.
- The Python test suite was run on the updated source copy: 62 passed, 4 subtests passed.
- GUI visual launch was not tested in this build environment; run the application locally after applying the patch.
