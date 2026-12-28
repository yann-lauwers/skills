---
name: analysing-recordings
description: Reads a recording through a subagent and brings back what it shows and says. Use when the user's message carries a recording (.mp4, .mov, .m4a) whose content the work needs.
---

A recording is read by a **reader subagent**, so its frames and transcript never enter this conversation. Only the **hand-back** does: a **listing** of the user's points, one block per point. The listing is your brief; the user gets a **recap** of it.

## Steps

1. Send one **reader subagent** per message, however many recordings the message carries, on Opus at medium effort. Give it:
   - the path of [READER.md](READER.md), to follow;
   - the absolute path of every recording;
   - the user's message, word for word, with any text they pasted alongside it.

2. Send the user the **recap**, through the tool that shows a message mid-turn when there is one. It is the whole message: one numbered line per point, recording and message merged, in the user's language, fifteen words or so:

   `<n>. **<the element, in a few words>** → <what you will do, or the question you will answer>`

   An **unclear** point's line says so and names the reading you take.

3. Carry on in the same turn, from the blocks. A point that asks a question gets its answer, and is built only if the user asked for that too. Stop to ask only where a wrong reading would be hard to undo. A point handed to another agent goes as its row and block, whole, with the repo it lives in. Open a block's still only to judge the look yourself or to attach it somewhere.

4. The user corrects a point, at any time → rewrite its block from their words, redo what rested on it, and send that point's recap line again. A correction that needs the recording looked at again, or a stretch they say was missed → a new **reader subagent** with that time window and their correction.

A hand-back that reads **silent** carries no listing: tell the user in one line that the recording holds no voice, and ask for a new one.
