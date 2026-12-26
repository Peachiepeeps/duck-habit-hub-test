# Duckie Days development

## Start a session

1. Confirm the target is **Peachiepeeps/duck-habit-hub-test**. Read [DEVELOPMENT-STATUS.md](DEVELOPMENT-STATUS.md) before continuing. Compare its checkpoint with the current branch, newer commits, outstanding work and local changes. Preserve work in progress.
2. Follow the owner's latest request. For "continue", resume the recorded next step within the prior authorization. Do not replay finished work. Check [DECISIONS.md](DECISIONS.md) and only the relevant chapter when a change touches a design rule.
3. Use focused searches, short progress reports and targeted tests. Batch related work. Avoid repeatedly reading whole archives or generating a ZIP for each small change.

## Delivery

- Use GitHub directly for authorized changes. The target is the **Duckie Days TEST** app. Never write to the production repository or change real player saves. Never promote temporary test unlocks to production.
- Check repository, working branch and the actual Pages source before publishing. Use a test-only development branch for gameplay work. Preserve the current delivery method recorded in the status file. Never force-push or overwrite a newer branch.
- Local previews are for testing only. A local change, a commit, a push, a merge and a verified published app are different milestones. Report the last one actually observed. Verify the remote revision, Pages result and served build before reporting deployment. Keep phone acceptance separate.
- If a task calls for ZIP installation, follow the existing workflow and exact filename pattern in the status file. Do not replace delivery with pasted code or silently switch workflows. If access fails, state the specific blocker and preserve the work.
- Do not clear site data to refresh the app. Keep test storage, service workers, caches and saves isolated. Use disposable fixtures. No deployment or major activation is implied by these instructions.

## Finish a batch

Update DEVELOPMENT-STATUS.md with the branch, latest verified game commit, what changed, checks actually run, unresolved blockers and one concrete next step. Record any unpushed work explicitly. Use the last known game SHA, not the SHA of the status edit itself. Update DECISIONS.md only for confirmed decisions or clearly labeled open questions. Keep both files concise and free of secrets, player data and private chat content.
