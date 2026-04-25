# PawPal+

**PawPal+** is an AI-powered daily schedule builder for pet owners. It combines a greedy scheduling algorithm with a Retrieval-Augmented Generation (RAG) pipeline to suggest species- and age-appropriate care tasks and explain the generated schedule using evidence-based pet care guidelines.

---

## Demo

[![Watch the demo](https://cdn.loom.com/sessions/thumbnails/01f96b958fe04b8d9961e6820424078f-with-play.gif)](https://www.loom.com/share/01f96b958fe04b8d9961e6820424078f)

---

## Original Project (Modules 4-5)

The original PawPal+ was built in Modules 4-5 as a pure algorithmic scheduling tool with no AI features. Its goals were to let a pet owner enter their pets and care tasks, then automatically generate an optimized daily plan that fit within their available time budget. The system sorted tasks by time-of-day preference and priority, detected scheduling conflicts, and produced a plain-text summary explaining which tasks were scheduled and which were skipped.

---

## Title and Summary

**PawPal+ : AI-Powered Pet Care Scheduler**

PawPal+ helps busy pet owners stay consistent with pet care by automatically suggesting the right tasks for their pet based on species and age, then building an optimized daily schedule. Instead of guessing what a 9-year-old dog needs versus a kitten, the app retrieves expert care guidelines and uses Gemini to turn them into a personalized task list and schedule explanation. This matters because pet care routines are easy to neglect when owners are unsure what to prioritize — PawPal+ removes the guesswork.

---

## Architecture Overview

The system has two RAG pipelines that run at different moments:

**RAG Flow 1: Task Suggestion (when a pet is added)**
The owner enters a pet's name, species, and age. The retriever searches the local Knowledge Base for matching guidelines (filtered by species and age group). Those guidelines are passed to Gemini, which returns a structured JSON list of 3–5 recommended tasks. These are auto-added to the task table, and the owner can delete any they don't want.

**RAG Flow 2: Schedule Reasoning (when the schedule is generated)**
The Scheduler runs its greedy algorithm to produce a DailyPlan. The same retriever fetches relevant guidelines for that pet, and Gemini uses both the schedule data and the retrieved guidelines to write a personalized, natural-language explanation of the plan.

**Key components:**

|   Component   |       File       |                 Role                     |
|---------------|------------------|------------------------------------------|
| Streamlit UI  | `app.py`         | User input, task table, schedule display |
| Knowledge Base| `pet_care_kb.py` | 14 pet care guidelines + retriever       |
| RAG Advisor   | `rag_advisor.py` | Calls Gemini with retrieved context      |
| Core System   |`pawpal_system.py`| Task, Pet, Owner, Scheduler, DailyPlan   |
| Gemini LLM    | external API     | Suggests tasks + writes AI reasoning     |
| Human (owner) | —----------------| Reviews AI-suggested tasks               |

See `uml_design.md` for the full data flow and class diagrams.

---

## Setup Instructions

**1. Clone or download the project**

Go to the [PawPal+ repo](https://github.com/migyny/applied-ai-system-project) and clone or download the code.

**2. Install dependencies**
```
pip install -r requirements.txt
```

**3. Get a Google AI Studio API key**
- Go to [aistudio.google.com](https://aistudio.google.com)
- Click **Get API key** → **Create API key**
- Copy the key (starts with `AIza...`)

**4. Run the app**

Run the app by typing ```python -m streamlit run app.py``` in your terminal


**5. Enter your API key**
- In the running app, open the left sidebar
- Paste your API key into the **Google AI Studio API key** field
- You will see "AI reasoning enabled" when it is accepted

## Sample Interactions

### Example 1: Adding a senior dog

**Input:** Owner adds *Mochi*, species: dog, age: 9

**AI-suggested tasks auto-added to table:**
```
1. Morning Walk       walk      20 min   priority 1   morning
2. Breakfast          feed      10 min   priority 1   morning
3. Dinner             feed      10 min   priority 1   evening
4. Joint Supplement   meds      5 min    priority 1   morning
5. Brushing           grooming  15 min   priority 2   afternoon
```
The retriever matched the senior dog guidelines (shorter walks, joint care, consistent feeding) and Gemini translated them into concrete tasks.

---

### Example 2: Generating a schedule with limited time

**Input:** Owner: Jordan, 45 available minutes. Mochi has 5 tasks totalling 60 min.

**Schedule output:**
```
Scheduled (3 tasks):
  - [morning] Morning Walk (20 min, priority 1)
  - [morning] Breakfast (10 min, priority 1)
  - [morning] Joint Supplement (5 min, priority 1)

Skipped (2 tasks):
  - Dinner (10 min, priority 1)
  - Brushing (15 min, priority 2)
```

**AI Reasoning:**
> Mochi's morning walk, breakfast, and joint supplement are all well-prioritized — senior dogs benefit from shorter, gentle walks rather than one long session, and consistent meal timing prevents digestive issues. The skipped dinner is a concern since feeding is essential for health; try to free up 10 minutes in the evening to ensure Mochi gets both meals. As a tip for a 9-year-old dog, consider adding orthopedic bedding and keeping the environment warm to support joint health.

---

### Example 3: Adding a kitten

**Input:** Owner adds *Luna*, species: cat, age: 0

**AI-suggested tasks auto-added:**
```
1. Morning Feeding     feed    10 min   priority 1   morning
2. Midday Feeding      feed    10 min   priority 1   afternoon
3. Evening Feeding     feed    10 min   priority 1   evening
4. Playtime           other    15 min   priority 2   afternoon
5. Brushing          grooming  10 min   priority 3   evening
```
The retriever matched the kitten guideline recommending 3–4 small meals daily and daily interactive play.

---

## Design Decisions

**Why RAG instead of just prompting Gemini directly?**
Without retrieval, Gemini would generate plausible-sounding but generic advice (e.g., "dogs need exercise"). With the Knowledge Base, the advice is grounded in specific, curated guidelines matched to the exact species and age, the model cannot invent durations or facts not in the retrieved context.

**Why a local knowledge base instead of a vector store?**
For 14 guidelines, a simple keyword-and-category matcher is faster, cheaper, and fully offline. A vector database would only add value if the knowledge base grew to hundreds of entries.

**Why a greedy scheduler instead of an optimal one?**
Greedy is predictable and easy to explain: users can understand why tasks were skipped. An optimal bin-packing approach would be harder to justify in the AI reasoning step and would add complexity for marginal real-world benefit.

**Trade-off: auto-add vs. checkbox confirmation:**
Tasks are auto-added when a pet is created so users immediately see a realistic schedule. The delete button gives full control without adding a confirmation step that would slow down the workflow.

**Trade-off: API key in sidebar vs. environment variable:**
The sidebar input keeps the app self-contained and easy to demo without any setup beyond `streamlit run`. For a production deployment, the key should move to a server-side environment variable.

---

## Testing Summary

**Result: 8 out of 8 tests passed.**

Run tests yourself with:
```
pytest test_pawpal.py -v
```

Tests are split into two groups:

**Scheduling logic (3 tests):**
1. `test_mark_complete_changes_status`: verifies task status transitions correctly from `pending` to `complete`
2. `test_add_task_increases_count`: verifies pet task count increments when a task is added
3. `test_sort_by_time_then_priority`: verifies the scheduler sorts by time slot first, then by priority

**RAG retriever (5 tests, no API key required):**
4. `test_retriever_returns_results_for_adult_dog`: retriever returns at least one guideline for an adult dog with a walk task
5. `test_retriever_senior_dog_gets_senior_guidelines`: a 9-year-old dog receives senior-specific walking advice (not generic adult advice)
6. `test_retriever_kitten_gets_kitten_guidelines`: a cat aged 0 receives kitten-specific feeding guidelines
7. `test_retriever_meds_guideline_always_present`: medication guideline is always retrieved when the meds category is requested
8. `test_retriever_no_cross_species_bleed`: cat-specific guidelines do not appear when retrieving guidelines for a dog

**What worked well:**
- The greedy scheduler reliably fits tasks within the time budget
- The RAG retriever correctly filters by species and age group: senior dog advice differs clearly from puppy advice
- The delete-button table gives owners a natural way to trim AI suggestions

**What didn't work as expected:**
- Early Gemini model versions (`gemini-2.0-flash`, `gemini-2.0-flash-lite`) had zero free-tier quota; `gemini-2.5-flash` was the model that actually worked
- Gemini sometimes wrapped JSON output in markdown code fences - solved with a regex strip before parsing
- The initial reasoning prompt caused Gemini to cite internal guideline numbers (e.g., "as per guideline [2]") that users never see - fixed by explicitly instructing it not to cite numbers

**What I learned:**
Prompt wording has a large effect on output quality. Small changes, like "weave the reasoning naturally" vs. "cite the guidelines", produced very different user-facing results without changing any logic.

---

## Reflection

Building PawPal+ showed that AI is most useful when it is constrained. A free-form Gemini prompt would answer any pet care question, but it would also hallucinate facts and give the same generic advice for a puppy and a senior dog. Adding the retrieval layer forced the model to work from specific, vetted information — the output became more trustworthy precisely because its scope was narrowed.

The human-in-the-loop design (auto-suggest + delete button) also highlighted an important principle: AI should lower the effort required to do the right thing, not make decisions for the user. Suggesting tasks is helpful, forcing them is not.
