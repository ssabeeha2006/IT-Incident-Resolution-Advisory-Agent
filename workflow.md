# IT Incident Resolution Advisory Agent
## System Workflow Diagram

### 1. Workflow Overview

The IT Incident Resolution Advisory Agent follows a structured process to analyze employee IT issues, verify recorded outages, retrieve relevant troubleshooting guidance, track completed steps, and determine whether human IT support is required.

The project also includes AI-assisted query rewriting, evidence-based retrieval, LangGraph workflow orchestration, and conversation memory components.

The Python decision engine remains responsible for operational decisions. The language model assists with understanding, explanation, and limited query rewriting.

### 2. Main Incident Resolution Workflow

```mermaid
flowchart TD
    A([Start]) --> B[Employee Enters Incident Details]
    B --> C{Validate Required Inputs}

    C -->|Invalid| D[Display Validation Error]
    D --> Z([End])

    C -->|Valid| E[Check Recorded Service Outages]

    E --> F{Outage Status}

    F -->|Active| G[Display Active Outage Update]
    F -->|Monitoring| H[Display Monitoring Information]
    F -->|Unknown| I[Report Status Cannot Be Confirmed]

    G --> Z
    H --> Z
    I --> Z

    F -->|Resolved or No Matching Record| J[Search Historical Incidents]

    J --> K[Retrieve Troubleshooting Evidence from PDF]
    K --> L{Evidence Relevant?}

    L -->|No Sufficient Evidence| M[Stop and Request Human Review]
    M --> Z

    L -->|Relevant| N[Initialize Troubleshooting Tracker]
    N --> O[Update Completed and Pending Steps]
    O --> P{Is the Issue Resolved?}

    P -->|Yes| Q[Mark Issue as Resolved]
    Q --> R[Skip Escalation and Ticket Creation]
    R --> Z

    P -->|No| S[Evaluate Escalation Rules]
    S --> T{Escalation Required?}

    T -->|No| U[Provide Further Troubleshooting Advice]
    U --> Z

    T -->|Yes| V[Check for Duplicate Ticket]
    V --> W{Duplicate Exists?}

    W -->|Yes| X[Display Existing Ticket Details]
    W -->|No| Y[Create Support Ticket]

    X --> AA[Recommend Human IT Support]
    Y --> AA
    AA --> Z
```

### 3. AI-Assisted Evidence Retrieval

The project uses the PDF troubleshooting guide as its knowledge source.

```mermaid
flowchart TD
    A[Employee Symptom Description] --> B[Initial PDF Retrieval]
    B --> C[Evaluate Retrieved Evidence]

    C -->|Relevant| D[Return Troubleshooting Steps]
    C -->|Partly Relevant or Not Relevant| E[Attempt One Query Rewrite]

    E --> F{Rewrite Successful?}

    F -->|No| G[Stop Retrieval and Report Limitation]
    F -->|Yes| H[Retry PDF Retrieval Once]

    H --> I[Evaluate Evidence Again]

    I -->|Relevant| D
    I -->|Insufficient Evidence| G
```

Retrieval safeguards:

- Evidence is classified as Relevant, Partly relevant, or Not relevant.
- A query rewrite is attempted only when needed.
- At most one alternative query and one additional retrieval attempt are allowed.
- If sufficient evidence is unavailable, unsupported troubleshooting instructions are not provided.
- The source document and available section information are included with retrieved guidance.

### 4. LangGraph Workflow and Conversation Memory

The project includes a LangGraph workflow to organize incident processing.

```mermaid
flowchart TD
    A([Start Workflow]) --> B[Receive Incident State]
    B --> C[Process Incident Using Decision Engine]
    C --> D{Processing Result}

    D -->|Missing Information| E[Needs Information]
    E --> F[Save Workflow State]

    F --> G[Receive Missing Information]
    G --> C

    D -->|Outage or Insufficient Evidence| H[Human Review]
    D -->|Normal Processing| I[Final Result]

    H --> J([End])
    I --> J
```

Conversation memory:

- Uses LangGraph's MemorySaver checkpointer.
- Uses a thread identifier to maintain context within a workflow thread.
- Allows a workflow to continue when required information is supplied later.
- A new thread does not inherit the previous thread's conversation context.
- Memory is session-based and is not permanent across application restarts.

### 5. Explanation of Main Incident Resolution Stages

**Stage 1 – Incident Input**

The employee provides:
- Employee ID
- Office location
- IT service
- Operating system
- Issue description
- Previously completed troubleshooting steps

**Stage 2 – Input Validation**

The system checks required information and whether the selected service and operating system are supported.

**Stage 3 – Outage Verification**

The system checks outage records before individual troubleshooting.

- Active: Display the recorded outage update and stop individual troubleshooting.
- Monitoring: Display monitoring information and defer individual troubleshooting.
- Unknown: Report that outage status cannot be confirmed.
- Resolved or no matching record: Continue individual troubleshooting without claiming that the service is healthy.

**Stage 4 – Historical Incident Search**

The system searches incident records for similar previous IT problems.

**Stage 5 – Evidence-Based Troubleshooting Retrieval**

Relevant troubleshooting instructions are extracted from the IT Troubleshooting Guide PDF.

**Stage 6 – Query Rewriting**

If the original search does not retrieve sufficient evidence, the AI component may generate one meaning-preserving alternative query and retry retrieval once.

**Stage 7 – Attempt Tracking**

The system maintains troubleshooting steps as completed or pending to reduce unnecessary repetition.

**Stage 8 – Resolution Check**

The employee indicates whether the issue has been resolved.

- Yes: Skip escalation and ticket creation.
- No: Evaluate the configured escalation rules.

**Stage 9 – Escalation Evaluation**

The escalation checker compares incident details and completed troubleshooting counts with configured escalation conditions.

**Stage 10 – Ticket Management**

If escalation is required, the system checks existing ticket records before creating a new ticket.

- Duplicate found: Display the existing ticket information.
- No duplicate found: Create a new support ticket.

**Stage 11 – Human IT Support**

Cases requiring further assistance are identified for human IT support.

### 6. Main Workflow Components

| Component | Responsibility |
|---|---|
| app.py | Streamlit user interface |
| decision_engine.py | Incident decision logic |
| lookup_tools.py | Outage, incident, troubleshooting and ticket operations |
| agent_tools.py | Callable AI lookup tools |
| attempt_tracker.py | Troubleshooting progress |
| escalation_checker.py | Escalation evaluation |
| llm_agent.py | Groq language model integration |
| workflow.py | LangGraph workflow |
| integrated_workflow.py | Workflow integration and conversation memory |
| evidence_retriever.py | Evidence classification and retrieval retry |
| save_result.py | Advisory result saving |
| outages.csv | Outage records |
| incidents.csv | Historical incident records |
| escalation_rules.json | Escalation conditions |
| tickets.csv | Support ticket records |
| IT_Troubleshooting_Guide.pdf | Troubleshooting knowledge base |

### 7. Workflow Design Principles

1. Outage verification takes priority over individual troubleshooting.
2. Missing information must be validated before processing.
3. Historical incident information supports troubleshooting decisions.
4. Troubleshooting instructions must be supported by available evidence.
5. Completed troubleshooting steps should not be unnecessarily repeated.
6. Query rewriting and retrieval retries must be limited.
7. Escalation must follow configured conditions.
8. Duplicate ticket creation must be prevented.
9. Uncertain information must be communicated honestly.
10. The language model must not independently override Python decision rules.
11. Human IT support remains responsible for further intervention.

### 8. Conclusion

The workflow provides a structured incident-resolution process by combining input validation, outage verification, historical incident retrieval, evidence-based troubleshooting, attempt tracking, escalation evaluation, and ticket management.

AI-assisted explanation, query rewriting, LangGraph orchestration, and conversation memory provide additional support while keeping operational decisions within the Python decision engine.

The application acts as an IT support advisory system rather than an autonomous replacement for human IT personnel.

**Note:** Sample records and escalation configurations are demonstration data. They must not be treated as verified live company records or approved production IT policies.