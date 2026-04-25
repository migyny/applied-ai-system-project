from __future__ import annotations
from pawpal_system import Pet

# Each entry has: species list, age_groups list, categories list, and guideline text.
# The retriever matches on all three dimensions to find relevant guidelines for a pet.
KNOWLEDGE_BASE: list[dict] = [
    # ── Dogs ──────────────────────────────────────────────────────────────────
    {
        "id": "dog_walk_adult",
        "species": ["dog"],
        "age_groups": ["adult"],
        "categories": ["walk"],
        "content": (
            "Adult dogs (1–7 years) need 30–60 minutes of walking daily. Regular walks "
            "prevent obesity, boredom-related destructive behavior, and maintain joint health. "
            "Large breeds may require up to 2 hours of activity spread across the day."
        ),
    },
    {
        "id": "dog_walk_senior",
        "species": ["dog"],
        "age_groups": ["senior"],
        "categories": ["walk"],
        "content": (
            "Senior dogs (7+ years) benefit from shorter, gentler walks (15–20 minutes) "
            "two to three times a day rather than one long session. Watch for signs of "
            "joint pain: lagging behind, stiffness after rest, or reluctance to climb stairs."
        ),
    },
    {
        "id": "dog_walk_puppy",
        "species": ["dog"],
        "age_groups": ["puppy"],
        "categories": ["walk"],
        "content": (
            "Puppies (under 1 year) should have limited exercise — roughly 5 minutes per "
            "month of age, up to twice daily. Over-exercising developing joints can cause "
            "long-term orthopedic damage. Prioritize socialization over distance."
        ),
    },
    {
        "id": "dog_feed",
        "species": ["dog"],
        "age_groups": ["puppy", "adult", "senior"],
        "categories": ["feed"],
        "content": (
            "Feed dogs on a consistent schedule. Puppies need 3–4 meals daily; adults do "
            "well on 2 meals; seniors benefit from 2 smaller, easily digestible meals. "
            "Consistent timing prevents digestive upset and helps regulate weight."
        ),
    },
    {
        "id": "dog_grooming",
        "species": ["dog"],
        "age_groups": ["puppy", "adult", "senior"],
        "categories": ["grooming"],
        "content": (
            "Regular grooming keeps the coat healthy and allows early detection of skin "
            "issues or parasites. Double-coated or long-haired breeds need weekly brushing; "
            "short-haired breeds can go monthly. Introduce grooming early to build tolerance."
        ),
    },
    {
        "id": "dog_senior_general",
        "species": ["dog"],
        "age_groups": ["senior"],
        "categories": ["walk", "feed", "meds", "grooming", "other"],
        "content": (
            "Senior dogs often need joint supplements (glucosamine/chondroitin) and more "
            "frequent vet check-ups (every 6 months). Keep their environment warm, provide "
            "orthopedic bedding, and avoid sudden changes to their routine."
        ),
    },
    {
        "id": "dog_puppy_general",
        "species": ["dog"],
        "age_groups": ["puppy"],
        "categories": ["walk", "feed", "meds", "grooming", "other"],
        "content": (
            "Puppies sleep 16–18 hours a day — schedule short activity bursts with nap "
            "time in between. The socialization window (8–16 weeks) is critical: safe "
            "exposure to sounds, people, and environments shapes adult behavior."
        ),
    },
    # ── Cats ──────────────────────────────────────────────────────────────────
    {
        "id": "cat_feed_adult",
        "species": ["cat"],
        "age_groups": ["adult"],
        "categories": ["feed"],
        "content": (
            "Adult cats (1–10 years) do best with 2–3 measured meals per day rather than "
            "free-feeding, which leads to obesity in roughly 60% of indoor cats. Wet food "
            "supports hydration; a mix of wet and dry promotes dental health."
        ),
    },
    {
        "id": "cat_feed_kitten",
        "species": ["cat"],
        "age_groups": ["kitten"],
        "categories": ["feed"],
        "content": (
            "Kittens need 3–4 small meals daily to support rapid growth. Use kitten-formula "
            "food with higher protein and calorie density until 12 months. Never feed cow's "
            "milk — most cats are lactose intolerant."
        ),
    },
    {
        "id": "cat_feed_senior",
        "species": ["cat"],
        "age_groups": ["senior"],
        "categories": ["feed"],
        "content": (
            "Senior cats (10+ years) are prone to kidney disease and hyperthyroidism. "
            "Wet food or water-added meals support kidney function. Watch for weight loss, "
            "increased thirst, or changes in appetite — all are early warning signs."
        ),
    },
    {
        "id": "cat_grooming",
        "species": ["cat"],
        "age_groups": ["kitten", "adult", "senior"],
        "categories": ["grooming"],
        "content": (
            "Most cats self-groom, but brushing 2–3 times per week (daily for long-haired "
            "breeds) reduces hairballs and matting. Senior cats groom less effectively and "
            "need more help. Regular brushing also detects lumps or skin changes early."
        ),
    },
    {
        "id": "cat_play",
        "species": ["cat"],
        "age_groups": ["kitten", "adult", "senior"],
        "categories": ["other"],
        "content": (
            "Indoor cats need at least 15–30 minutes of active play daily to prevent "
            "boredom-related issues (over-eating, aggression, anxiety). Interactive wand "
            "toys mimic hunting and are especially important for single-cat households."
        ),
    },
    {
        "id": "cat_senior_general",
        "species": ["cat"],
        "age_groups": ["senior"],
        "categories": ["walk", "feed", "meds", "grooming", "other"],
        "content": (
            "Senior cats often develop arthritis — provide ramps or steps to favourite "
            "spots and low-sided litter boxes. Bi-annual vet visits are recommended. "
            "Watch for vocalization at night, which can signal cognitive dysfunction."
        ),
    },
    # ── Any species ───────────────────────────────────────────────────────────
    {
        "id": "any_meds",
        "species": ["dog", "cat", "other"],
        "age_groups": ["puppy", "kitten", "adult", "senior"],
        "categories": ["meds"],
        "content": (
            "Medications must be given at consistent times to maintain therapeutic blood "
            "levels — set a daily alarm if needed. Never skip a dose or double up. Always "
            "complete the full course of antibiotics even if symptoms improve."
        ),
    },
    {
        "id": "any_priority",
        "species": ["dog", "cat", "other"],
        "age_groups": ["puppy", "kitten", "adult", "senior"],
        "categories": ["walk", "feed", "meds", "grooming", "other"],
        "content": (
            "When time is limited, prioritize: medications first (never miss doses), "
            "feeding second (essential for health), exercise/play third (mental and "
            "physical wellbeing), grooming last (can be safely rescheduled)."
        ),
    },
]


def _age_group(species: str, age: int) -> str:
    s = species.lower()
    if s == "cat":
        if age < 1:
            return "kitten"
        return "senior" if age >= 10 else "adult"
    if s == "dog":
        if age < 1:
            return "puppy"
        return "senior" if age >= 7 else "adult"
    # other species
    if age < 1:
        return "puppy"
    return "senior" if age >= 8 else "adult"


def retrieve_guidelines(pet: Pet, categories: list[str] | None = None) -> list[str]:
    """Return relevant care guidelines for *pet* from the knowledge base.

    Matches entries by species AND age group AND at least one task category.
    If *categories* is None, uses all categories from the pet's task list.
    """
    group = _age_group(pet.species, pet.age)
    species_key = pet.species.lower()
    task_cats = set(categories or [t.category for t in pet.tasks])

    seen: set[str] = set()
    results: list[str] = []

    for entry in KNOWLEDGE_BASE:
        if entry["id"] == "any_priority":
            continue  # appended separately at the end
        if species_key not in entry["species"]:
            continue
        if group not in entry["age_groups"]:
            continue
        if not task_cats.intersection(entry["categories"]):
            continue
        if entry["id"] not in seen:
            seen.add(entry["id"])
            results.append(entry["content"])

    # Priority guideline is always relevant
    priority = next(e for e in KNOWLEDGE_BASE if e["id"] == "any_priority")
    if priority["id"] not in seen:
        results.append(priority["content"])

    return results
