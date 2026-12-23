---
name: mr-description
description: Create a simple markdown file who summarize the current branch/merge request following the gitlab template. Use when the user asks to write the merge request description.
---

# Skill: Generate MR description

When the user asks for a MR description, merge request recap, or similar:

1. Run `git diff origin/dev...HEAD --stat` and `git log origin/dev...HEAD --oneline` to understand the scope of changes.
2. Read the MR template at `.gitlab/merge_request_templates/Default.md`.
3. Fill in the template based on the diff and the conversation context in english !
4. Output the result as temporary markdown file so the user can copy it directly.

## Rules

- The first line must be the branch name (matches `%{source_branch}` in the template). then the word "Closes #`%(branch_number)`" to auto close the issue in gitlab. 
- **Summary** — group changes by area (CI/CD, models, tests, docs, etc.) using bold headers and bullet lists.
- **What is the current bug behavior** — only fill in if the branch contains fixes; skip or omit otherwise.
- **What is the expected correct behavior** — describe the post-fix or post-feature state.
- **Relevant logs** — include only if error messages or stack traces are available in the conversation.
- **Possible fixes** — if all fixes are already applied, write "All fixes applied — see commit history." with a pointer to any relevant doc file if one exists.
- Keep the language English throughout.

Put the final file into `.claude/tmp/`