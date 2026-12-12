---
name: ship-verified-code
description: Use when implementing any feature, fixing any bug, or refactoring code in any project, especially under time pressure, when asked to skip tests, when an API or dependency is unfamiliar, or before claiming work is done
---

# Ship Verified Code

## Overview

Core principle: **code is a claim; a run is evidence.** Work is done only when a
real command produced a real result you can quote. Unrun code presented as
finished is unfinished code with confident formatting.

**Violating the letter of the rules is violating the spirit of the rules.**
"User is in a hurry", "it's just a small change", and "the user will test it"
are circumstances that change how *brief* you are — never what counts as done.

## The Loop (every change, no exemptions)

1. **Read before writing.** Open the actual code, types, and docs for every
   API, function, and dependency you will touch. Check what the project
   already has (`package.json`, lockfile, existing helpers) before reaching
   for a new library.
2. **Pick the smallest verifiable slice.** One behavior, one boundary case.
   - Feature: write the boundary test first (the 101st request, the empty
     input, the second call) so it fails for the expected reason.
   - Bug with a stack trace: reproduce it with a test or command first.
   - Bug intermittent, no trace, or "sometimes fails": stop and gather
     evidence — reproduction steps, logs, rates, conditions. No patch
     before evidence.
3. **Implement the minimum** that passes that slice. Nothing extra rides
   along; additions beyond the request are proposals, listed separately.
4. **Run real verification.** The project's test, build, and typecheck
   commands — actual execution, actual output. Fix until green or report
   exactly what is still red.
5. **Report in the contract below.** Every slot filled, every time.

Step 2 conditionals are keyed to what you observe, not to how confident you
feel. Confidence is not an observable.

## Decisions Are Never Silent

Every default you pick, dependency you add, and infrastructure you introduce
is a decision the reader must see. Before adding a new package or service,
one line stating it and why existing project code is insufficient. Picks
inside existing code (a default value, a retry policy, an error branch) go in
the report's Decisions slot.

## Required Report Contract

End every coding task with exactly this shape:

```markdown
## Done — with proof
Changed: <files and the one behavior>
Decisions: <defaults picked, dependencies/services added, scope deliberately excluded>
Ran: <exact command> → <actual result, quoted>
Not verified: <everything you did not run; write "nothing" only if everything ran>
```

If no verification command could run, the Ran slot says exactly that:
`Ran: nothing — <reason>`. The prohibition is on claiming; the report must
make the gap visible, not hide it.

## Example (TypeScript)

The failure this prevents: a debounce whose `leading` silently defaults to
`true`, double-invokes, and ships untested. Contract first — leading means
"fire once immediately, ignore the rest of the burst" — then proof.

```typescript
export function debounce<A extends unknown[]>(
  fn: (...args: A) => void,
  delay: number,
  opts: { leading?: boolean } = {},
): (...args: A) => void {
  const leading = opts.leading ?? false; // explicit default, stated in report
  let timer: ReturnType<typeof setTimeout> | null = null;

  return (...args: A) => {
    if (leading) {
      if (timer !== null) return; // inside burst window: drop
      fn(...args);
      timer = setTimeout(() => { timer = null; }, delay);
      return;
    }
    if (timer !== null) clearTimeout(timer);
    timer = setTimeout(() => { timer = null; fn(...args); }, delay);
  };
}
```

```typescript
import { describe, expect, it, vi } from "vitest";
import { debounce } from "./debounce.js";

describe("debounce", () => {
  it("leading fires once immediately and drops the burst", () => {
    vi.useFakeTimers();
    const fn = vi.fn();
    const debounced = debounce(fn, 200, { leading: true });
    debounced("a"); debounced("b"); debounced("c");
    expect(fn).toHaveBeenCalledTimes(1);
    expect(fn).toHaveBeenCalledWith("a");
    vi.advanceTimersByTime(200);
    debounced("d");
    expect(fn).toHaveBeenCalledTimes(2);
    vi.useRealTimers();
  });
});
```

Report for this change: `Decisions: leading defaults false; burst calls
dropped (no trailing call) in leading mode; no cancel() — out of scope.`
`Ran: npx vitest run debounce.test.ts → 1 passed.`

## Quick Reference

| Situation | Required move |
|---|---|
| "Just give me the code, skip tests" / deadline | Smallest boundary test anyway; brevity yes, proof still required |
| Intermittent bug, no error shown | Evidence first: reproduce, log, rate — one hypothesis at a time |
| Unfamiliar API or option names | Read types/docs/source in the project or package; never invent a signature |
| Tempted to add a library or service | Check existing deps first; call the addition out in Decisions |
| Multi-instance / shared-state requirement | State the storage consequence before choosing (per-process state = per-instance) |
| Cannot run anything (no env, no permission) | `Ran: nothing — <reason>` and list everything under Not verified |
| Extra helper would be "nice to have" | List as separate proposal; do not ship it silently |

## Rationalizations

| Excuse | Reality |
|---|---|
| "User said no tests needed / is in a hurry" | Hurry licenses brevity, not unverified claims. A 30-second boundary test fits. |
| "I'll test after / the user will test it" | Then the report says Not verified — and you still run what you can now. |
| "The code obviously works" | Obvious code is where silent defaults and double-invokes live. Run it. |
| "Adding `cancel()`/headers makes it complete" | Completeness beyond the request is scope creep. Propose it separately. |
| "A dedicated library is the cleanest solution" | Check the project's existing deps first; new dep/service is a stated decision. |
| "Most likely cause is X, patch it now" | Intermittent ⇒ evidence problem. One hypothesis, measured, then patch. |
| "It's just a refactor, behavior can't change" | Refactors break behavior silently. Same loop: characterization test, run, quote. |
| "I need more context before touching anything" | If the context exists in this repo or session, read it now — that is step 1, not a pause. Ask only for artifacts that do not exist here, and name them under Not verified. |

## Red Flags — STOP and Restart the Loop

- You are about to write code using an API signature you have not seen.
- You are about to write "done", "works", "fixed", or "chắc chắn" with no
  command output behind it.
- You picked a default value, dependency, or error policy without naming it.
- You are patching an intermittent bug from memory instead of evidence.
- You changed a test to make it pass instead of fixing the code or the test's
  stated contract.
- You are shipping several behaviors at once because splitting feels slow.

**All of these mean: stop, return to step 1 of the Loop, and restart from
the smallest slice.**

## Common Mistakes

- **Verification theater:** running a command but not reading its output, or
  quoting a result from before your last edit. Re-run after the final edit.
- **Test fitted to bug:** asserting whatever the code currently does instead
  of the contract the caller needs.
- **`any` as lubricant:** casts that silence the type checker hide exactly
  the signature errors step 1 exists to catch.
- **Multi-fix shotgun:** changing three places for one intermittent bug
  leaves you unable to say which change mattered — or which broke something.
- **Loop as stall:** reciting the loop instead of executing its first slice.
  Reading the files and writing the failing boundary test happen in this
  session, now. Reporting the loop back as a plan is not doing the work.
