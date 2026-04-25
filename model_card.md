# PawPal+ Project Reflection

## Limitations and Biases

The scheduler uses a greedy, first-fit algorithm: it processes tasks in sorted order and skips any task that does not fit in the remaining time budget. This means a single long low-priority task scheduled early can block several shorter high-priority tasks, even though swapping them would produce a better plan. The system also allocates the owner's time to pets in list order, so the first pet added always gets first access to the full budget. Pets added later are systematically disadvantaged, which is an unfair bias introduced by the data structure rather than any real-world priority. Additionally, the default task durations are pulled from a hardcoded species-and-category lookup table. These defaults reflect general assumptions about dogs and cats and may not match the needs of individual animals, which could cause the scheduler to over- or under-estimate time for specific pets.

## Potential Misuse and Prevention

The system is a personal scheduling tool, so large-scale misuse is unlikely. The main risk is over-reliance: an owner could blindly follow the generated plan and skip tasks the scheduler marked as skipped, even when those tasks are medically necessary (for example, medication or a vet-prescribed feeding schedule). To prevent this, the system could mark certain task categories as non-skippable and surface a clear warning when such a task cannot fit in the available time, rather than silently placing it in the skipped list. A second risk is that `detect_conflicts` currently only prints a message and does not block or adjust scheduling, so an owner could receive a plan with unresolved time conflicts without realizing it. Making conflict detection block scheduling or trigger a required resolution step would close that gap.

## What Surprised Me During Testing

The most surprising moment was discovering that each pet was independently receiving the full time budget rather than sharing it. Logically, I assumed the shared-budget constraint was obvious, but the bug slipped through because the code was structured to call `generate_plan` per pet without passing the remaining balance forward. It was only visible when I tested two pets together and noticed the total scheduled time exceeded what the owner had available. This surprised me because the error was not in the sorting or priority logic I had been focused on, but in how state was passed between calls. It reinforced that unit tests on individual methods are not enough. Integration-level behavior needs its own tests.

## AI Collaboration

I used AI throughout the project for design feedback, debugging, and refactoring suggestions.

**Helpful suggestion:** During the design phase I had the Scheduler accept both an owner and a pet as separate parameters. The AI pointed out that since Owner already holds references to its pets, passing a pet independently creates a risk of accidentally scheduling a pet that does not belong to that owner. It suggested the Scheduler take only an Owner and call `owner.get_pets()` internally. This was a genuine design improvement that made the relationship between classes safer and cleaner, and I accepted it.

**Flawed suggestion:** When the AI implemented default task durations for dogs and cats, it hardcoded `priority = 2` for every default task. This would have meant that any task created from a default would silently inherit a fixed medium priority, removing the owner's ability to set priority themselves. I caught this by reading the generated code carefully before running it. The fix was to remove the hardcoded priority from the defaults entirely and require the caller to supply it.
