# Knowledge Start transformation

## What a reader encounters

The Start page presents five broad tracks, followed by a suggested route through
20 courses and 129 lessons at the time of review. The A to Z and glossary help
someone who already knows a term. The lesson on AXI's five channels has a
stepper and checks with feedback. A visitor wondering when data actually moves
has to find that lesson before they can try the idea.

This is a review of the page and lesson structure. We have no measured drop-off
or learner scores. The hypothesis is that a concrete question helps a visitor
choose where to start and gives them a reason to open the next lesson.

## Options considered

| Option | Benefit | Cost or constraint |
| --- | --- | --- |
| More filters | Fast lookup by a known term | Already addressed separately in #730 |
| A new introductory course | A continuous beginner narrative | Repeats foundational material and adds another course to choose from |
| Short, question-led paths | Lets a visitor test an idea before committing to a course | Requires keeping examples aligned with the linked lessons |
| Personal recommendations | Could tailor the next lesson | Needs a learner model and decisions about storing progress |

## Implementation plan and scope of this change

1. Put six questions before the track list. Keep one direct jump to all courses.
   Show only a topic and question until a reader expands it. Keep each path
   independent so readers can compare examples.
2. Introduce one situation with enough information to reason about it. Ask for
   a prediction. Give every choice a specific explanation and allow retries.
   Keep feedback local to the question, without scores, tracking or accounts.
3. Reveal a worked solution on request, even without an answer. Use a table
   where comparing rows or columns exposes the mistake. Follow with three
   links ordered from context to application.
4. Preserve the existing track and course generators. Put the paths outside
   their replacement regions. Keep all text and tables in HTML. Enable answer
   buttons only after attaching handlers. Do not fetch lessons on page load.
5. Check every destination against the published route and independently
   compute the expected gate and handshake rows in tests. Run the learner
   page, catalogue and site checks before opening the draft.

## Teaching map and evidence

See the [answer-by-answer fact check](knowledge-factcheck/home/study.md) for source rows and worked calculations.

The examples are exercises derived from existing lessons. The numerical
inputs and bus trace are teaching examples. The linked lessons carry the
technical background and sources.

| Question | Misconception to address | Worked result and source |
| --- | --- | --- |
| What does a chip designer buy? | A licence delivers a physical chip | Reuse a design, then check its connections. [Chip IP](../site/knowledge/what-is-chip-ip/index.html) |
| When do OR and XOR disagree? | Both mean at least one | Compare the two outputs for all four inputs. Only 11 differs. [Gates](../site/knowledge/gates-and-truth-tables/index.html) |
| Why screen dies? | One die's yield describes a pair | Under independence, 0.9 times 0.9 gives 0.81. [Known good die](../site/knowledge/known-good-die/index.html) |
| Where did memory come from? | An omitted assignment writes zero | Trace the last write and specify the disabled value. [Accidental latch](../site/knowledge/accidental-latch/index.html) |
| Which edge transfers data? | Earlier READY can be used later | Sample both signals on the same edge. Only edge 3 transfers. [AXI](../site/knowledge/axi-five-channels/index.html) |
| Which test is missing? | Hitting every size and operation covers every pair | A two by two grid exposes the missing long write. [Crosses](../site/knowledge/crosses-and-holes/index.html) |

## Acceptance and follow-up

- At 320 and 1280 CSS pixels, expand every path with Enter, choose each
  answer with Space and inspect the selected state and feedback. Check for
  sideways scrolling, keyboard focus and contrast in both themes.
- Block the study script. Every question, worked solution, table and lesson
  link must still be available. No inactive answer buttons should appear.
- Run the navigation freshness check. Confirm every path has three distinct
  live lessons and the original suggested route is reachable in one click.
- In a future usability session, ask a beginner to find the gate example and
  an engineer to diagnose the missing bus test. Record where each hesitates,
  whether they explain the result unaided and which lesson they choose next.
  If people miss the full catalogue, move its jump above the question heading.

## Ideas for later curriculum work

These are candidates for separate lesson research under KNOWLEDGE_RULES.md.
They are outside the six implemented paths.

1. **Backpressure across several beats.** After the single AXI transfer,
   follow data values across a stalled burst. Ask which beats were accepted
   and which payload must stay stable. Check the trace against the protocol.
2. **From a hole to a targeted test.** Start from the missing long write,
   inspect a constraint and predict whether a new seed could reach it.
   Verify the answer with a reproducible simulation and coverage report.
3. **When yield assumptions fail.** Compare independent die failures with
   a shared defect on a small labelled grid. Derive both counts explicitly
   before introducing any manufacturing data.
