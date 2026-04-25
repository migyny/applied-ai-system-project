import pandas as pd
import streamlit as st
from pawpal_system import Task, Pet, Owner, Scheduler, DEFAULT_DURATIONS

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")
st.title("🐾 PawPal+")

st.markdown("""
<style>
/* Bigger padding on all buttons */
div[data-testid="stButton"] > button {
    padding: 0.5rem 2rem !important;
    font-size: 1rem !important;
}
/* Keep delete buttons compact and centered */
div[data-testid="stButton"] > button[key^="del"] {
    padding: 0.25rem 0.5rem !important;
    width: 100% !important;
    justify-content: center !important;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar: AI settings ─────────────────────────────────────────────────────
with st.sidebar:
    st.header("AI Settings")
    api_key = st.text_input(
        "Google AI Studio API key",
        type="password",
        help="Enter your Google AI Studio key to enable AI-powered schedule reasoning (RAG).",
    )
    if api_key:
        st.success("AI reasoning enabled")
    else:
        st.info("No API key — using basic reasoning")

# ---------------------------------------------------------------------------
# Owner
# ---------------------------------------------------------------------------
st.subheader("Owner")
col1, col2 = st.columns(2)
with col1:
    owner_name = st.text_input("Owner name", value="Jordan")
with col2:
    available_minutes = st.number_input(
        "Available minutes today", min_value=10, max_value=480, value=60
    )

# ---------------------------------------------------------------------------
# Pets
# ---------------------------------------------------------------------------
st.subheader("Pets")

if "pets" not in st.session_state:
    st.session_state.pets = []

col1, col2, col3 = st.columns(3)
with col1:
    pet_name = st.text_input("Pet name", value="Mochi")
with col2:
    species = st.selectbox("Species", ["dog", "cat", "other"])
with col3:
    age = st.number_input("Age (years)", min_value=0, max_value=30, value=3)

if st.button("Add pet"):
    existing_names = [p.name for p in st.session_state.pets]
    if pet_name in existing_names:
        st.error(f"A pet named '{pet_name}' is already added.")
    else:
        new_pet = Pet(name=pet_name, species=species, age=int(age))
        st.session_state.pets.append(new_pet)
        st.success(f"Added {pet_name}!")
        if api_key:
            from rag_advisor import suggest_tasks_for_pet
            with st.spinner(f"Suggesting tasks for {pet_name}..."):
                try:
                    suggested = suggest_tasks_for_pet(new_pet, api_key)
                    added = 0
                    for t in suggested:
                        task_id = f"task_{len(st.session_state.tasks) + 1}"
                        new_task = Task(
                            task_id=task_id,
                            name=t["name"],
                            category=t["category"],
                            duration_minutes=int(t["duration_minutes"]),
                            priority=int(t["priority"]),
                            time_of_day=t.get("time_of_day"),
                        )
                        if new_task.is_valid():
                            st.session_state.tasks.append({"task": new_task, "pet": pet_name})
                            added += 1
                    st.info(f"Added {added} suggested tasks for {pet_name}. Delete any you don't need.")
                except Exception as exc:
                    st.warning(f"Could not suggest tasks: {exc}")

if st.session_state.pets:
    st.write("Current pets:")
    pets_df = pd.DataFrame([
        {"name": p.name, "species": p.species, "age": p.age}
        for p in st.session_state.pets
    ], index=range(1, len(st.session_state.pets) + 1))
    st.table(pets_df)
else:
    st.info("No pets yet. Add one above.")

# ---------------------------------------------------------------------------
# Tasks
# ---------------------------------------------------------------------------
st.subheader("Tasks")

if "tasks" not in st.session_state:
    st.session_state.tasks = []

PRIORITY_MAP = {"high": 1, "medium": 2, "low": 3}

if not st.session_state.pets:
    st.info("Add a pet first before adding tasks.")
else:
    pet_names = [p.name for p in st.session_state.pets]
    assigned_to = st.selectbox("Assign task to", pet_names)

    col1, col2, col3 = st.columns(3)
    with col1:
        task_name = st.text_input("Task name", value="Morning walk")
        category = st.selectbox("Category", ["walk", "feed", "meds", "grooming", "other"])
    with col2:
        selected_pet = next((p for p in st.session_state.pets if p.name == assigned_to), None)
        species_defaults = DEFAULT_DURATIONS.get(selected_pet.species.lower(), {}) if selected_pet else {}
        default_duration = species_defaults.get(category, 15)
        duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=default_duration)
        time_of_day = st.selectbox("Time of day", ["morning", "afternoon", "evening", "anytime"])
    with col3:
        priority_label = st.selectbox("Priority", ["high", "medium", "low"])

    if st.button("Add task"):
        task_id = f"task_{len(st.session_state.tasks) + 1}"
        tod = None if time_of_day == "anytime" else time_of_day
        new_task = Task(
            task_id=task_id,
            name=task_name,
            category=category,
            duration_minutes=int(duration),
            priority=PRIORITY_MAP[priority_label],
            time_of_day=tod,
        )
        if new_task.is_valid():
            st.session_state.tasks.append({"task": new_task, "pet": assigned_to})
        else:
            st.error("Task has invalid fields — check duration and priority.")

if st.session_state.tasks:
    st.write("Current tasks:")
    COL_W = [0.4, 1.2, 2.2, 1.2, 1.4, 0.9, 1.3, 0.5]
    hcols = st.columns(COL_W)
    for col, label in zip(hcols, ["#", "Pet", "Name", "Category", "Duration (min)", "Priority", "Time of day", ""]):
        col.markdown(f"<div style='text-align:center; font-weight:bold'>{label}</div>", unsafe_allow_html=True)
    st.markdown("<hr style='margin:2px 0 8px 0; border-color:#444;'>", unsafe_allow_html=True)

    to_delete = None
    for i, entry in enumerate(st.session_state.tasks):
        t = entry["task"]
        rcols = st.columns(COL_W)
        for col, val in zip(rcols, [str(i+1), entry["pet"], t.name, t.category,
                                     str(t.duration_minutes), str(t.priority),
                                     t.time_of_day or "anytime"]):
            col.markdown(f"<div style='text-align:center'>{val}</div>", unsafe_allow_html=True)
        if rcols[7].button("✕", key=f"del_{i}"):
            to_delete = i

    if to_delete is not None:
        st.session_state.tasks.pop(to_delete)
        st.rerun()

st.divider()

# ---------------------------------------------------------------------------
# Generate Schedule
# ---------------------------------------------------------------------------
st.subheader("Build Schedule")

if st.button("Generate schedule"):
    if not st.session_state.pets:
        st.warning("Add at least one pet before generating a schedule.")
    elif not st.session_state.tasks:
        st.warning("Add at least one task before generating a schedule.")
    else:
        owner = Owner(name=owner_name, available_minutes=int(available_minutes))

        add_error = False
        for pet in st.session_state.pets:
            fresh_pet = Pet(name=pet.name, species=pet.species, age=pet.age)
            for entry in st.session_state.tasks:
                if entry["pet"] == pet.name:
                    try:
                        fresh_pet.add_task(entry["task"])
                    except ValueError as e:
                        st.error(f"Task error: {e}")
                        add_error = True
            owner.add_pet(fresh_pet)

        if add_error:
            st.stop()

        scheduler = Scheduler(owner)

        conflicts = scheduler.detect_conflicts()
        if conflicts:
            st.warning("Conflicts detected — review before proceeding:")
            for msg in conflicts:
                st.warning(f"⚠ {msg}")

        plans = scheduler.generate_all_plans()
        st.session_state.plans = plans

        # RAG: generate AI reasoning for each plan if an API key is present
        if api_key:
            from rag_advisor import generate_ai_reasoning
            ai_reasonings: dict[str, str | None] = {}
            with st.spinner("Generating AI-powered advice..."):
                for plan in plans:
                    try:
                        ai_reasonings[plan.pet.name] = generate_ai_reasoning(plan, api_key)
                    except Exception as exc:
                        ai_reasonings[plan.pet.name] = None
                        st.warning(f"AI reasoning failed for {plan.pet.name}: {exc}")
            st.session_state.ai_reasonings = ai_reasonings
        else:
            st.session_state.ai_reasonings = {}

        st.success("Schedule generated!")

if "plans" in st.session_state and st.session_state.plans:
    for plan in st.session_state.plans:
        st.text(plan.summary())
        total = len(plan.scheduled) + len(plan.skipped)
        rate = len(plan.scheduled) / total if total else 0.0
        st.metric(
            label=f"{plan.pet.name} — tasks scheduled",
            value=f"{len(plan.scheduled)}/{total}",
            delta=f"{rate:.0%} scheduled",
        )
        with st.expander(f"Reasoning — {plan.pet.name}"):
            ai_text = st.session_state.get("ai_reasonings", {}).get(plan.pet.name)
            if ai_text:
                st.caption("AI-powered reasoning (RAG — retrieved pet care guidelines)")
                st.write(ai_text)
            else:
                st.text(plan.reasoning())
