# Improvements

Write rules for the edits a retro makes. `SKILL.md` decides which findings become edits and which changes wait for the user; this file is how each edit lands.

## Rules for every edit

1. Find the authored source of the target. An installed copy, a plugin cache, a generated file, and a mirror are never edited: a change there is lost on the next install or render. When the source cannot be found or written, keep the improvement as a recommendation and name the file that would change.
2. Read the whole target before editing it, and note the text of the region you will change.
3. Write the general rule the pattern shows, never the incident. "Run the type checker before reporting done" is a rule; "the build failed on Tuesday" is not.
4. Give each rule one home. When the target already holds a rule on the subject and the new evidence only sharpens it, change that rule. When the new evidence conflicts with it, propose the change with both texts; never leave two rules that disagree, and never weaken one on your own.
5. Make the smallest change that removes the friction, and leave everything else in the file byte for byte.
6. Check the change. Read the changed region back. Run the check the target's repository defines for that file, such as a skill linter, and parse a changed configuration file with the tool that reads it. Run only checks that read: a check that would write elsewhere, spend, publish, or deploy is not run, and the change is reported as unchecked. A change that fails its check is reverted.
7. Record the change for the report: the file, the finding behind it, and how to undo it. Undo is the before and after text of the region this run changed, or "delete the file" for a file this run created. Never quote a secret: when the region holds a credential or a token, describe the change instead.

## A new skill

Create a skill only when both hold: workflows mode classed the procedure `extracted`, and the skill-gap check shows no installed skill owns the job. When the check has not run for that workflow in this report, run it first. A gap with no extracted procedure stays a missing-skill brief.

- Put the skill where the user's own skills live, following the conventions of that location: its directory layout, its frontmatter fields, and its registration files.
- Name the directory and the skill for the job, in lowercase hyphenated words.
- Write the description as the trigger: when an agent should reach for the skill, and the nearest job it is not for.
- Write the body from the extracted workflow: its inputs, its steps in order, each decision point, and the condition that ends each step. Keep only what the successful instances share.
- State what the skill may change and what done looks like.

## A changed skill

| Finding | Change |
|---|---|
| A trigger finding: the single owning skill did not fire | Rewrite the description so the words of the missed requests trigger it, without widening it past its stated exclusions. Leave the body alone |
| Agents rushed or skipped a step | Sharpen that step's finish line: the condition under which the step is done |
| Agents misread a step the same way more than once | Rewrite the step in the words the sessions show agents understand, keeping its force |
| The skill gave an instruction the user then corrected | Change the instruction to the corrected form |
| A step is never reached or never changes behavior | Propose its removal |

## An instruction file

The instruction file is the one the harness loads for the scope where the rule applies: the project's file for a project rule, the user's file for a rule that holds everywhere. A project fact never goes into the user-wide file.

State the rule as an instruction the agent can follow and check, in the file's own style and section order.

## A setup

A setup change fixes a configuration cause the sessions show: a tool the agent needed and could not reach, a hook that fails, a setting the agent works around each session.

- Change the smallest setting that removes the cause, in the configuration file the harness documents for it.
- When the cause is a command the agent rediscovers each session, record the command in the project's instruction file under the one-home rule.
