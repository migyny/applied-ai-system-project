"""RAG-powered schedule advisor.

How it works:
1. Retrieve relevant pet care guidelines from the local knowledge base
   (matched by species, age group, and task categories).
2. Pass the retrieved guidelines + the generated schedule to Claude.
3. Claude uses the guidelines — not general knowledge alone — to produce
   a personalised, evidence-based explanation of the plan.
"""

import json
import re
import google.generativeai as genai
from pawpal_system import DailyPlan, Pet
from pet_care_kb import retrieve_guidelines


def generate_ai_reasoning(plan: DailyPlan, api_key: str) -> str:
    """Return an AI-generated, RAG-backed explanation for *plan* using Gemini."""
    all_categories = [t.category for t in plan.scheduled + plan.skipped]
    guidelines = retrieve_guidelines(plan.pet, categories=all_categories)

    scheduled_lines = "\n".join(
        f"  • {t.name} ({t.category}, {t.duration_minutes} min, {t.time_of_day or 'anytime'}, priority {t.priority})"
        for t in plan.scheduled
    ) or "  (none)"

    skipped_lines = "\n".join(
        f"  • {t.name} ({t.category}, {t.duration_minutes} min, priority {t.priority})"
        for t in plan.skipped
    ) or "  (none)"

    guidelines_text = "\n".join(f"[{i+1}] {g}" for i, g in enumerate(guidelines))

    prompt = f"""\
You are a knowledgeable, friendly pet care advisor. \
Use ONLY the retrieved guidelines below to support your advice — do not invent facts not present in them.

PET PROFILE
  Name:    {plan.pet.name}
  Species: {plan.pet.species}
  Age:     {plan.pet.age} year(s)
  Time allocated: {plan.available_minutes} min (used {plan.total_minutes} min)

SCHEDULED TASKS
{scheduled_lines}

SKIPPED TASKS (ran out of time)
{skipped_lines}

RETRIEVED PET CARE GUIDELINES
{guidelines_text}

Write a friendly 3–5 sentence explanation that:
1. Confirms why the scheduled tasks are appropriate (weave the reasoning naturally — do NOT cite guideline numbers).
2. Flags any concern about skipped tasks (especially medications or high-priority items).
3. Gives one specific, actionable tip suited to {plan.pet.name}'s species and age."""

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text


def suggest_tasks_for_pet(pet: Pet, api_key: str) -> list[dict]:
    """Use RAG to suggest appropriate daily tasks for a newly added pet.

    Retrieves species+age-matched guidelines, then asks Gemini to return
    a structured JSON list of recommended tasks.
    Returns a list of dicts with keys:
      name, category, duration_minutes, priority (1-3), time_of_day (str or None)
    """
    all_categories = ["walk", "feed", "meds", "grooming", "other"]
    guidelines = retrieve_guidelines(pet, categories=all_categories)
    guidelines_text = "\n".join(f"[{i+1}] {g}" for i, g in enumerate(guidelines))

    prompt = f"""\
Based on the retrieved pet care guidelines below, suggest 3–5 appropriate daily tasks \
for this pet. Use the guidelines to choose realistic durations and priorities.

PET: {pet.name}, {pet.species}, {pet.age} year(s) old

RETRIEVED GUIDELINES:
{guidelines_text}

Return ONLY a JSON array with no extra text. Each object must have exactly:
  "name"             : short task name (string)
  "category"         : one of "walk", "feed", "meds", "grooming", "other"
  "duration_minutes" : integer 5–60
  "priority"         : 1 (high), 2 (medium), or 3 (low)
  "time_of_day"      : "morning", "afternoon", "evening", or null

Example format:
[
  {{"name": "Morning walk", "category": "walk", "duration_minutes": 30, "priority": 1, "time_of_day": "morning"}},
  {{"name": "Breakfast", "category": "feed", "duration_minutes": 10, "priority": 1, "time_of_day": "morning"}}
]"""

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    text = response.text.strip()
    # Strip markdown code fences if Gemini wraps output in ```json ... ```
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)
