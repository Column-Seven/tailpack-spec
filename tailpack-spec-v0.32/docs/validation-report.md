# v0.32 build verification — 2026-12-31

Base: previously delivered tailpack-spec-v0.31.zip, SHA-256 ed2d3f525e94ffa5121f592317994bd6aa2e14965ea428834f1249997b6a88d5. The prior SPEC and validation report are preserved byte-for-byte as versioned archives. All inherited historical schemas, examples, identity/resource helpers, and test files are unchanged. Earlier report: [v0.31](validation-report-v0.31.md).

- All 60 unittest cases pass (48 inherited, 12 new, including multiple negative subtests).
- Draft 2020-12 schema meta-validation passes for Tail v0.32, TailPack v0.32 and standalone behavioral profile. The cryptographic identity schema is unchanged.
- All six standalone interview-derived examples, collection Tail, six-member pack, migrated resource pack and resource manifest validate. Existing v0.31 resource semantics and version-only migration are exercised.
- Negative tests reject prompt digest tampering, missing/duplicate protocol and finding IDs, cross-reference failures, interview claims presented as measured or validated results, unsupported validated recommendations, unverified configuration/isolation, invalid dates, invalid history relationships, and undeclared executable controls.
- The Paseo preview emits a loss warning without adding any assessment prompt, recommendation, execution permission or provider config.
- Synthetic benchmark fixtures exercise the validator only, not actual model performance. All six research examples have empty observed_behavior arrays and only hypotheses. Some identity/settings/context are unverified; caveats are explicit.
- No new model call, live test, permission change, network resource acquisition, deployment, repository publication or integration was performed for this revision. Actual empirical validation, model attestation, trusted evidence review, management-policy implementation and statistical analysis remain future work.
