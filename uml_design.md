# PawPal+ System Design

---

## 1. Data Flow Diagram

```mermaid
flowchart TD
    Human(["👤 Pet Owner"])

    subgraph INPUT["INPUT"]
        A[Owner name\n+ available minutes]
        B[Pet name, species, age\n+ API key]
    end

    subgraph KB["Knowledge Base  ──  pet_care_kb.py"]
        KBstore[(14 pet care\nguidelines)]
        Retriever["Retriever\nmatches by species\n+ age group\n+ task category"]
        KBstore --> Retriever
    end

    subgraph RAG1["RAG Flow 1 — Task Suggestion"]
        G1["Gemini LLM\ngemini-2.5-flash"]
        TaskJSON["Suggested tasks\n(JSON)"]
        G1 --> TaskJSON
    end

    subgraph HUMAN_REVIEW["👤 Human Review"]
        TaskTable["Task Table\n(auto-filled)"]
        Delete["Owner deletes\nunwanted tasks"]
        TaskTable --> Delete
    end

    subgraph CORE["Core Scheduler  ──  pawpal_system.py"]
        Scheduler["Scheduler\n(greedy algorithm)"]
        DailyPlan["DailyPlan\n(scheduled + skipped)"]
        Scheduler --> DailyPlan
    end

    subgraph RAG2["RAG Flow 2 — Schedule Reasoning"]
        G2["Gemini LLM\ngemini-2.5-flash"]
        Reasoning["AI reasoning text\n(personalised advice)"]
        G2 --> Reasoning
    end

    subgraph OUTPUT["OUTPUT"]
        Schedule["📋 Daily Schedule\n+ completion rate"]
        Advice["💬 AI Reasoning\n(RAG-grounded)"]
    end

    %% Input wiring
    Human -->|fills in| INPUT
    Retriever -->|matched guidelines| G1
    TaskJSON --> TaskTable
    Delete -->|confirmed tasks| Scheduler
    A -->|available minutes| Scheduler

    %% RAG 2 wiring
    DailyPlan -->|schedule data| G2
    B -->|species + age| Retriever
    Retriever -->|matched guidelines| G2

    %% Output
    DailyPlan --> Schedule
    Reasoning --> Advice
    Human -->|reads & verifies| OUTPUT
```

---

## 2. Class Diagram

```mermaid
classDiagram
    class Owner {
        +String name
        +int available_minutes
        +list pets
        +add_pet(pet)
        +get_pets()
    }

    class Pet {
        +String name
        +String species
        +int age
        +list tasks
        +int task_count
        +add_task(task)
        +remove_task(task_id)
        +get_tasks()
    }

    class Task {
        +String task_id
        +String name
        +String category
        +int duration_minutes
        +int priority
        +String time_of_day
        +String status
        +mark_in_progress()
        +mark_complete()
        +is_valid()
    }

    class Scheduler {
        +Owner owner
        +generate_plan(pet, available)
        +generate_all_plans()
        +sort_by_priority(tasks)
        +detect_conflicts()
    }

    class DailyPlan {
        +Owner owner
        +Pet pet
        +int available_minutes
        +list scheduled
        +list skipped
        +int total_minutes
        +completion_rate()
        +summary()
        +reasoning()
    }

    class KnowledgeBase {
        +list entries
        +retrieve_guidelines(pet, categories)
        -_age_group(species, age)
    }

    class RAGAdvisor {
        +suggest_tasks_for_pet(pet, api_key)
        +generate_ai_reasoning(plan, api_key)
    }

    Owner "1" --> "0..*" Pet : owns
    Pet "1" o-- "0..*" Task : has
    Scheduler --> Owner : takes
    Scheduler ..> DailyPlan : produces
    DailyPlan --> Pet : references
    RAGAdvisor --> KnowledgeBase : retrieves from
    RAGAdvisor ..> Task : suggests
    RAGAdvisor ..> DailyPlan : explains
```

---

## 3. Component Summary

|   Component   |       File       |                 Role                     |
|---------------|------------------|------------------------------------------|
| Streamlit UI  | `app.py`         | User input, task table, schedule display |
| Knowledge Base| `pet_care_kb.py` | 14 pet care guidelines + retriever       |
| RAG Advisor   | `rag_advisor.py` | Calls Gemini with retrieved context      |
| Core System   |`pawpal_system.py`| Task, Pet, Owner, Scheduler, DailyPlan   |
| Gemini LLM    | external API     | Suggests tasks + writes AI reasoning     |
| Human (owner) | —----------------| Reviews AI-suggested tasks               |
