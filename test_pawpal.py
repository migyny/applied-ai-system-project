from pawpal_system import Task, Pet, Owner, Scheduler
from pet_care_kb import retrieve_guidelines


def test_mark_complete_changes_status():
    task = Task(task_id="t1", name="Walk", category="walk", duration_minutes=30, priority=1)
    assert task.status == "pending"
    task.mark_complete()
    assert task.status == "complete"


def test_add_task_increases_count():
    pet = Pet(name="Buddy", species="dog", age=3)
    assert pet.task_count == 0
    task = Task(task_id="t1", name="Feed", category="feed", duration_minutes=10, priority=2)
    pet.add_task(task)
    assert pet.task_count == 1


def test_sort_by_time_then_priority():
    owner = Owner(name="Alex", available_minutes=120)
    scheduler = Scheduler(owner)

    tasks = [
        Task("t1", "Evening Meds",   "meds", 10, priority=1, time_of_day="evening"),
        Task("t2", "Morning Walk",   "walk", 30, priority=2, time_of_day="morning"),
        Task("t3", "Morning Feed",   "feed", 10, priority=1, time_of_day="morning"),
        Task("t4", "Afternoon Play", "play", 20, priority=2, time_of_day="afternoon"),
    ]

    sorted_tasks = scheduler.sort_by_priority(tasks)
    names = [t.name for t in sorted_tasks]

    assert names == ["Morning Feed", "Morning Walk", "Afternoon Play", "Evening Meds"]


# ── RAG retriever tests (no API key required) ─────────────────────────────────

def test_retriever_returns_results_for_adult_dog():
    """Retriever should return at least one guideline for an adult dog with a walk task."""
    dog = Pet(name="Rex", species="dog", age=3)
    guidelines = retrieve_guidelines(dog, categories=["walk"])
    assert len(guidelines) > 0


def test_retriever_senior_dog_gets_senior_guidelines():
    """A 9-year-old dog should receive senior-specific walking advice."""
    senior = Pet(name="Old Rex", species="dog", age=9)
    guidelines = retrieve_guidelines(senior, categories=["walk"])
    combined = " ".join(guidelines).lower()
    assert "senior" in combined or "gentle" in combined or "7+" in combined


def test_retriever_kitten_gets_kitten_guidelines():
    """A cat aged 0 should receive kitten-specific feeding guidelines."""
    kitten = Pet(name="Luna", species="cat", age=0)
    guidelines = retrieve_guidelines(kitten, categories=["feed"])
    combined = " ".join(guidelines).lower()
    assert "kitten" in combined or "growth" in combined or "3" in combined


def test_retriever_meds_guideline_always_present():
    """Medication guideline must always be retrieved when the meds category is requested."""
    pet = Pet(name="Buddy", species="dog", age=3)
    guidelines = retrieve_guidelines(pet, categories=["meds"])
    combined = " ".join(guidelines).lower()
    assert "medication" in combined or "dose" in combined or "alarm" in combined


def test_retriever_no_cross_species_bleed():
    """Cat guidelines should not appear when retrieving guidelines for a dog."""
    dog = Pet(name="Rex", species="dog", age=3)
    guidelines = retrieve_guidelines(dog, categories=["feed"])
    combined = " ".join(guidelines).lower()
    assert "kitten" not in combined and "litter" not in combined
