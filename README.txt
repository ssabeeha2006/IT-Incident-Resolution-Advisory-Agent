# IT INCIDENT RESOLUTION ADVISORY AGENT

## 1. Project Overview

The IT Incident Resolution Advisory Agent is a Python-based application designed to assist employees and IT support teams in handling common IT-related issues.

The application collects incident details, checks recorded service outages, searches historical incidents, and retrieves relevant troubleshooting instructions from a PDF knowledge base.

It also tracks completed troubleshooting steps, evaluates configured escalation rules, and supports duplicate-checked ticket creation when human IT support is required.

The project includes AI-assisted explanation and query rewriting using a Groq language model, along with a LangGraph-based workflow and conversation memory components.

The application provides advisory support and does not replace the decisions or responsibilities of human IT support personnel.

## 2. Objectives

- Validate employee and incident information before processing.
- Check recorded outages before individual troubleshooting.
- Search historical incidents for similar problems.
- Retrieve relevant troubleshooting instructions from a PDF knowledge base.
- Track completed and pending troubleshooting steps.
- Avoid repeating troubleshooting steps already completed.
- Use evidence-based retrieval to identify relevant troubleshooting guidance.
- Allow a limited, meaning-preserving query rewrite when the original search is insufficient.
- Evaluate escalation conditions using configured rules.
- Prevent duplicate support ticket creation.
- Maintain conversation context within a workflow session.
- Identify cases that require human IT support.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Web-based user interface |
| LangChain Core | Tool and language-model integration |
| LangGraph | Workflow orchestration |
| Groq API | AI-assisted explanation and query rewriting |
| pypdf | Extracting text from PDF documents |
| CSV | Storing outage, incident, and ticket records |
| JSON | Storing escalation rules and advisory results |

## 4. Project Architecture

The project is organized into separate modules, with each module responsible for a specific task.

### Main Application Files

**app.py**
- Provides the Streamlit user interface.
- Collects employee and incident details.
- Accepts completed troubleshooting step information.
- Displays outage information, incident history, troubleshooting guidance, progress, escalation decisions, and ticket results.
- Sends collected information to the decision engine.

**decision_engine.py**
- Controls the main incident-resolution logic.
- Validates incident information.
- Coordinates outage checking, incident history search, and troubleshooting retrieval.
- Tracks troubleshooting progress.
- Checks whether the issue is resolved.
- Coordinates escalation evaluation and ticket creation.

**lookup_tools.py**
- Contains the main data lookup functions.
- Checks recorded service outage information.
- Searches historical incident records.
- Retrieves troubleshooting instructions from the PDF knowledge base.
- Creates support tickets after the required checks.

**agent_tools.py**
- Provides callable tools for the AI agent.
- Exposes the outage-checking, incident-history-search, and troubleshooting-retrieval functions.
- Keeps ticket creation separate from the LLM-callable lookup tools.

**attempt_tracker.py**
- Initializes troubleshooting step tracking.
- Updates step status as completed or pending.
- Calculates total, completed, and pending step counts.

**escalation_checker.py**
- Reads escalation rules from the JSON file.
- Checks whether configured escalation conditions are met.
- Returns the escalation decision and priority.

### AI and Workflow Files

**llm_agent.py**
- Connects to the Groq language model.
- Helps interpret user requests and explain decision results.
- Supports limited symptom-query rewriting.
- Keeps Python decision logic responsible for operational decisions.

**workflow.py**
- Defines the LangGraph workflow.
- Organizes incident processing into workflow stages.
- Routes cases based on the decision engine result.

**integrated_workflow.py**
- Integrates the workflow with conversation memory.
- Uses a thread identifier to maintain context within a session.
- Supports continuation when required information is missing.

**evidence_retriever.py**
- Retrieves troubleshooting guidance from the PDF knowledge base.
- Classifies retrieved evidence as Relevant, Partly relevant, or Not relevant.
- Allows at most one query rewrite and one additional retrieval attempt.
- Avoids returning unsupported troubleshooting instructions when evidence is insufficient.

**save_result.py**
- Saves advisory results in a local JSON file.
- Includes incident input, outcome, evidence, and related information.
- Prevents duplicate result entries.

## 5. Data and Knowledge Base

### data/

This folder contains the information used by the application.

**outages.csv**
- Stores recorded service outage information.
- Contains location, service, status, update message, and last-updated time.
- Used during the initial outage check.

**incidents.csv**
- Stores historical IT incident records.
- Used to find similar incidents based on location, service, operating system, and symptom.

**tickets.csv**
- Stores support ticket records.
- Used to maintain ticket information and check for possible duplicates.

**escalation_rules.json**
- Stores service-specific escalation conditions.
- Contains configured keywords, thresholds, and priority information.

**advisory_results.json**
- Stores saved advisory results when the result-saving module is used.

**DATA_NOTICE.txt**
- Explains the use and limitations of demonstration data.

### knowledge_base/

**IT_Troubleshooting_Guide.pdf**
- Contains troubleshooting instructions for supported IT services and operating systems.
- The application extracts relevant instructions from this document.

## 6. Incident Resolution Workflow

The application follows this sequence:

1. **Incident Input:** The employee enters the employee ID, location, service, operating system, and issue description.

2. **Input Validation:** The application checks required information and supported service and operating-system values.

3. **Outage Verification:** The application checks recorded outage information before individual troubleshooting.

4. **Historical Incident Search:** If the workflow can continue, the application searches for similar historical incidents.

5. **Evidence-Based Troubleshooting Retrieval:** Relevant instructions are retrieved from the PDF knowledge base.

6. **Query Rewriting:** If the original search is insufficient, the AI component may generate one meaning-preserving alternative query and retry retrieval once.

7. **Attempt Tracking:** Completed and pending troubleshooting steps are maintained.

8. **Resolution Check:** The application processes whether the issue has been resolved.

9. **Escalation Evaluation:** If the issue remains unresolved, configured escalation rules are evaluated.

10. **Ticket Management:** When escalation is required, the application checks for a possible duplicate before creating a support ticket.

11. **Human IT Support:** Cases requiring further assistance are identified for human IT support.

The Python decision engine remains responsible for operational decisions. The language model assists with understanding and explanation rather than independently deciding escalation or ticket creation.

## 7. Application Execution

### Prerequisites

- Python installed on the system.
- Visual Studio Code or another Python development environment.
- Required project files and folders.
- Internet connection when using the Groq API features.

### Step 1: Open the Project Folder

Open the project directory in Visual Studio Code.

### Step 2: Install Dependencies

Execute the following command in the terminal:

```bash
python -m pip install -r requirements.txt
```

### Step 3: Configure the Groq API Key

The AI components use an API key stored in an environment variable.

In PowerShell, configure it for the current terminal session:

```powershell
$env:GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Replace the placeholder with your own API key.

Do not hardcode API keys in Python files or upload them to GitHub.

### Step 4: Run the Streamlit Application

Execute:

```bash
python -m streamlit run app.py
```

### Step 5: Access the Application

Streamlit starts a local web server and displays a URL in the terminal.

Open the displayed local URL in a browser to access the application.

### Step 6: Run Individual Tests

The project includes test scripts for checking different components.

Examples:

```bash
python test_agent_tools.py
python test_workflow.py
python test_evidence_retriever.py
python test_query_rewrite.py
python test_rewrite_failure.py
python test_save_result.py
python test_integrated_workflow.py
python test_memory.py
```

These scripts test the corresponding components independently.

## 8. Supported Services and Operating Systems

The current application validates the following services:

- Wi-Fi
- Printer
- Email

Supported operating systems:

- Windows
- macOS

The application uses configured outage records, historical incidents, the troubleshooting guide, and escalation rules for its demonstration workflow.

## 9. Validation and Safety Measures

The application includes the following safeguards:

- Required incident information is validated before processing.
- Unsupported services and operating systems are rejected.
- Outage information is checked before individual troubleshooting.
- Unknown outage status is not treated as confirmation that a service is healthy.
- Previously completed steps are tracked to reduce repetition.
- Troubleshooting instructions are checked against available document evidence.
- Query rewriting and retrieval retries are limited.
- Ticket creation checks for possible duplicates.
- Escalation decisions use configured rules rather than invented conditions.
- Employees are not asked to provide passwords or one-time passwords.
- Troubleshooting recommendations must not instruct users to disable security controls.
- Cases requiring further assistance are identified for human IT support.
- The Groq API key is read from an environment variable.

## 10. Testing

The project includes test scripts for validating individual modules and integrated workflows.

The following test scenarios have been tested:

1. **Active Outage:** Verified that an active outage is identified and individual troubleshooting does not continue.
2. **No Matching Outage:** Verified that the workflow proceeds without claiming the service is healthy.
3. **Troubleshooting Retrieval:** Verified that relevant printer troubleshooting instructions are retrieved.
4. **Query Rewriting:** Verified that an alternative query can improve retrieval when the original query is insufficient.
5. **Retrieval Failure:** Verified that a simulated AI query-rewriting failure is handled without crashing.
6. **Attempt Tracking:** Verified completed and pending troubleshooting step counts.
7. **Escalation:** Verified escalation evaluation using configured thresholds.
8. **Ticket Creation:** Verified support ticket creation when escalation conditions are met.
9. **Duplicate Ticket Prevention:** Verified that an existing matching ticket is detected instead of creating another ticket.
10. **Conversation Memory:** Verified that a workflow can resume missing information within the same thread and that a new thread does not inherit the previous thread's context.
11. **Integrated Workflow:** Verified the incident-processing workflow and its decision result.
12. **Result Saving:** Verified duplicate prevention when saving advisory results.

Additional test evidence, including screenshots, should be maintained in the `test_evidence` folder.

## 11. Current Limitations

- The application uses structured CSV and JSON records rather than live enterprise IT systems.
- Incident matching uses basic keyword-based matching rather than advanced semantic search.
- Outage information depends on available records and does not independently verify live service health.
- Escalation thresholds and priorities are demonstration configurations that require confirmation from an authorized IT owner.
- Ticket creation updates a local CSV file rather than an actual enterprise ticketing platform.
- Troubleshooting guidance is limited to the contents of the provided PDF document.
- PDF retrieval depends on extractable text and does not perform OCR on scanned documents.
- Conversation memory is maintained during the workflow session and is not permanent across application restarts.
- AI-assisted features depend on API availability and a valid Groq API key.

## 12. Future Enhancements

- Integrate with live enterprise monitoring systems.
- Connect to an actual IT service management platform.
- Implement advanced semantic incident retrieval.
- Add user authentication and role-based access.
- Improve troubleshooting interaction with step-by-step confirmation.
- Add audit logs and reporting dashboards.
- Introduce persistent conversation memory.
- Improve document retrieval and support additional document formats.
- Deploy the application in a secure hosted environment.

## 13. Conclusion

The IT Incident Resolution Advisory Agent provides a structured approach to handling common IT incidents.

By combining outage verification, historical incident search, evidence-based document retrieval, troubleshooting attempt tracking, escalation evaluation, AI-assisted explanation, workflow orchestration, and duplicate-checked ticket management, the application helps organize the initial IT support process and identify incidents that require human intervention.

**Note:** The included sample records and escalation configurations are demonstration data. They must not be treated as verified live company records or approved production IT policies. Human IT support should review cases requiring further assistance.