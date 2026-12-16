# GitHub publishing notes

The public repository is live at [github.com/aishaamahran/numerical-monitor-csc4104](https://github.com/aishaamahran/numerical-monitor-csc4104). The `main` branch is pushed and tracks `origin/main`.

## Rola's authentic contributor commit

The current repository history has commits from Aisha's account only. To appear as a GitHub contributor without sharing credentials or fabricating authorship, Rola should fork the public repository on GitHub first, then clone her fork:

```powershell
git clone https://github.com/ROLA-USERNAME/numerical-monitor-csc4104.git
cd numerical-monitor-csc4104
git config user.name "Rola Hany"
git config user.email "EMAIL LINKED TO ROLA'S GITHUB ACCOUNT"
# make and review Rola's substantive assigned change
git add PATH-OF-CHANGED-FILES
git commit -m "Rola: describe the actual contribution"
git push
```

Because Rola is not currently a collaborator on Aisha's repository, a fork avoids sharing account access. Rola can push to her fork and open a pull request; Aisha can merge it after review. The commit email should be Rola's GitHub-provided no-reply address or another address verified on her account. Never paste a personal access token into source files or commit history.

## Team contribution history

Existing local commits use Aisha's authenticated account. Do not manufacture commits for Rola Hany or other roles. Suggested speaking split is A-D for Aisha and E-H for Rola, but this is not an authorship record. The actual two-person team also needs instructor approval because the brief describes eight team members.
