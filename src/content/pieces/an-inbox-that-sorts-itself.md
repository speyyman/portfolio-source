---
title: "An inbox that sorts itself"
lede: "Filing kept breaking my note system. So I stopped filing as I wrote, and gave the sorting to a few routines that have to ask me first."
description: "Why note systems fail at filing, and how a vault with one inbox, a weekly review and sorting that proposes before it acts takes the filing away. With the open starter kit and vault-publish."
kind: "essay"
project: "second-brain-os"
date: "2026-10-23"
meta: [{"k":"Essay","v":"23 October 2026"},{"k":"Built on","v":"Second Brain OS, an open starter kit"}]
---

### Where it breaks

I keep a notes app for ideas, links, plans and things to remember. I wanted it to be a “second brain”, one place that holds everything so my head doesn't have to. Mine lives in Obsidian, an app that keeps each note as a plain text file on my own computer.

For me it always went the same way. I'd start with a clean set of folders and file everything as it arrived. Then a thought would turn up that belonged in two folders, or in none. I'd put it somewhere temporary, and the temporary place filled up. A month later the system was abandoned, with a very tidy folder structure.

The reason wasn't discipline. Filing asks for a decision at the worst possible moment. When I capture something, I know less about it than I ever will. I don't know yet whether a thought about the garden is a project, a reading note or a passing mood. Pay that cost many times a day and you stop doing it.

So I changed one thing, and released the result as a starter kit. Nothing gets filed when I write it down.

### One door

Everything new goes to one folder, 00 Inbox. A thought, a link, a pasted article, a screenshot. The capture template asks one question, what the note is about, and Escape skips even that. There are no folders to choose and no tags to remember.

Capture follows the same rule. The instructions say it plainly: never make the owner decide a category now. Capture checks for an existing note on the same thing, so I don’t end up with three notes about one idea. Then it writes the note in my words, without polishing them, and says where it went in one line. It asks no follow-up question about categories. That is the weekly review’s job.

One exception: some things are not notes at all. “Call about the boards on Monday” needs a reminder, not a folder. So the capture rule is one question. Does this need a reminder? If yes, it goes to a task app. If not, it goes to the Inbox.

> The rule of the vault is to capture anywhere and sort once a week, so never make the owner decide a category now.

### Five questions, once a week

I still sort. I just do it once a week, in a twenty-minute review with a timer, when I know the things I didn't know at capture. By then I can tell whether the garden thought turned into a plan.

Where a note goes is not a matter of taste. It is five questions, asked in order, stopping at the first yes. Does it have a finish line? Projects. Did I look it up? Research. Did it come from my own head? Mind. Is it an ongoing part of life? Life. Is it finished? Archive. If none fits, the note stays in the Inbox, and the rules say in so many words that this is a valid outcome. A note that can wait another week is not a failure of the system. It is the system working.

Fixed questions make sorting boring, and boring is fast. There are eight top-level folders and no folder called Misc.

### Skills that ask

The sorting is what took the filing off my plate. Nothing runs in the background, watches the folder or edits notes overnight. Each job is a skill, a short file of instructions that runs only when I type its name. I have eleven of them, with one job each.

The inbox skill shows the difference. It reads every note in the Inbox in full, never deciding from the title. It searches the rest of the vault so duplicates get merged rather than filed twice. Then it shows one short table: note, destination, new type, a few words of reason. Merges and deletions are listed separately. Only after I say yes does it move anything, and it moves notes through Obsidian, so every link that pointed at them still works.

Deleting needs its own yes, even after I have said “go”. That one rule is why I trust the rest. I can live with a wrong proposal. I don't want one near my notes if it can be wrong silently and I can't undo it.

The weekly review works the same way. It summarises the week’s daily notes factually and asks what moved. It does not write my reflection or tell me how the week went.

Each project keeps exactly one next action, starting with a verb and small enough to start in about ten minutes. “Measure the sunny strip by the fence” is a next action. “Work on the garden” is not. The Home page shows one row per active project and that one cell, so it always tells me where to begin.

### Sharing without leaking

A second brain is useful because everything goes in. That is exactly what makes it dangerous to share. I wanted a way to share one project’s notes without opening the whole vault. That tool is called vault-publish.

The obvious risk is a note with something private in it. The less obvious one is a link, because the title of a private note sits right there in the sentence. In the starter vault, a hub note says “The rough costs are worked out in [[Budget scratchpad]], which stays in the vault.” The budget note is not marked for publishing. So vault-publish writes “The rough costs are worked out in a private note, which stays in the vault.”

Nothing is published by default. Every run needs at least one rule, such as publish: true in the note, a folder, or a tag, and a note must pass all of the rules given. Then a check reads exactly what would leave, code blocks included, for email addresses, phone numbers, street addresses, card numbers, keys, tokens and any word on a personal deny list. One finding and nothing is written.

### What it does not do

The skills don't think for me. They make sorting cheap, keep the next actions current and do the counting. Every decision that matters is still my yes or no, and I want it that way.

The privacy check finds the shapes of secrets, not their meaning. It will not notice a sentence about someone’s health or a photograph, so I read what would go out before it does. The vault also needs Obsidian to move files safely. Without Obsidian running, the skills hand me a list of moves instead of making them.

### The kit

Second Brain OS is open: the folder map, six templates, the manual, the eleven skills and vault-publish, with 102 tests and an end-to-end check that runs the tool the way a person would. Copy the vault folder, open it in Obsidian, add two plugins, and type /today.

[Source and starter vault](https://github.com/speyyman/second-brain-os) · [The privacy model](https://github.com/speyyman/second-brain-os/blob/main/docs/privacy-model.md)
