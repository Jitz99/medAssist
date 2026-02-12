# Requirements Document

## Introduction

The Smart Health Navigator is an AI-powered health assistance tool that provides two core capabilities: medical report analysis and symptom triage. The system analyzes uploaded health checkup reports to identify key metrics and concerning values, and provides an interactive chat interface for preliminary symptom assessment and specialist recommendations. The tool uses a multi-agent architecture with generator, evaluator, and optimizer agents to ensure safe, accurate, and responsible health information delivery.

## Glossary

- **System**: The Smart Health Navigator application
- **Report_Analyzer**: The component responsible for processing and analyzing medical reports
- **Symptom_Triage_Agent**: The conversational AI component that assesses symptoms and provides guidance
- **Generator_Agent**: The AI agent that creates initial medical responses
- **Evaluator_Agent**: The AI agent that reviews responses for safety and accuracy
- **Optimizer_Agent**: The AI agent that refines responses based on evaluator feedback
- **LLM_Provider**: The underlying language model service (OpenAI or Gemini)
- **Chat_Session**: A persistent conversation context for symptom triage
- **Medical_Report**: A document containing health checkup results and metrics
- **Demographics**: Patient information including age, height, weight, and gender
- **Specialist**: A medical professional with expertise in a specific area of medicine
- **Safety_Pipeline**: The three-stage process (generate → evaluate → optimize) ensuring response quality

## Requirements

### Requirement 1: Medical Report Upload and Processing

**User Story:** As a user, I want to upload my health checkup reports, so that I can receive an AI-powered analysis of my medical data.

#### Acceptance Criteria

1. WHEN a user uploads a medical report file, THE Report_Analyzer SHALL accept the file for processing
2. WHEN a user provides report text directly, THE Report_Analyzer SHALL process the text input
3. WHEN both file and text input are provided, THE Report_Analyzer SHALL prioritize the text input over the file
4. WHEN no report data is provided, THE System SHALL handle the empty input gracefully and return an appropriate message
5. THE Report_Analyzer SHALL support common medical report file formats

### Requirement 2: Patient Demographics Collection

**User Story:** As a user, I want to provide my demographic information, so that the analysis can be personalized to my profile.

#### Acceptance Criteria

1. THE System SHALL collect patient age as input
2. THE System SHALL collect patient height in centimeters as input
3. THE System SHALL collect patient weight in kilograms as input
4. THE System SHALL collect patient gender (Male, Female, Other) as input
5. WHEN demographic fields are not provided, THE System SHALL indicate "Not specified" in the analysis context

### Requirement 3: Medical Report Analysis

**User Story:** As a user, I want to receive a comprehensive analysis of my medical report, so that I can understand my health status and identify areas of concern.

#### Acceptance Criteria

1. WHEN analyzing a report, THE Report_Analyzer SHALL extract key findings from the medical data
2. WHEN analyzing a report, THE Report_Analyzer SHALL identify normal results
3. WHEN analyzing a report, THE Report_Analyzer SHALL identify abnormal results
4. WHEN analyzing a report, THE Report_Analyzer SHALL provide interpretation based on patient demographics
5. WHEN analyzing a report, THE Report_Analyzer SHALL generate a summary highlighting important metrics
6. WHEN analyzing a report, THE Report_Analyzer SHALL identify concerning values and trends
7. THE Report_Analyzer SHALL process reports through the Safety_Pipeline to ensure quality

### Requirement 4: Medical Disclaimers

**User Story:** As a system operator, I want all medical outputs to include appropriate disclaimers, so that users understand the limitations of AI-generated health information.

#### Acceptance Criteria

1. WHEN generating any medical analysis, THE System SHALL include the medical disclaimer
2. WHEN providing doctor recommendations, THE System SHALL include the data disclaimer
3. THE System SHALL append disclaimers to the final output if they are missing after the Safety_Pipeline
4. THE medical disclaimer SHALL state that the tool is not a substitute for professional medical advice
5. THE data disclaimer SHALL state that doctor lists are generated via automated search and may not be exhaustive

### Requirement 5: Symptom Triage Chat Interface

**User Story:** As a user, I want to chat with an AI assistant about my symptoms, so that I can receive preliminary guidance on what type of specialist to consult.

#### Acceptance Criteria

1. WHEN a user starts a symptom triage session, THE System SHALL create a unique Chat_Session identifier
2. WHEN a user sends a message, THE Symptom_Triage_Agent SHALL respond with relevant follow-up questions or guidance
3. THE Symptom_Triage_Agent SHALL maintain conversation context across multiple messages within a Chat_Session
4. WHEN a user describes symptoms, THE Symptom_Triage_Agent SHALL ask clarifying questions to gather more information
5. THE Symptom_Triage_Agent SHALL limit questioning to 3-4 questions maximum before providing recommendations

### Requirement 6: Symptom Triage State Machine

**User Story:** As a system designer, I want the symptom triage to follow a structured state machine, so that conversations progress logically toward actionable recommendations.

#### Acceptance Criteria

1. THE Symptom_Triage_Agent SHALL operate in one of three states: questioning, ask_location, or recommendation
2. WHEN in questioning state, THE Symptom_Triage_Agent SHALL ask ONE relevant follow-up question
3. WHEN sufficient symptom information is gathered, THE Symptom_Triage_Agent SHALL transition to ask_location state
4. WHEN in ask_location state, THE Symptom_Triage_Agent SHALL request the user's city
5. WHEN location is provided, THE Symptom_Triage_Agent SHALL transition to recommendation state
6. WHEN in recommendation state, THE Symptom_Triage_Agent SHALL identify an appropriate medical specialist
7. THE Symptom_Triage_Agent SHALL NOT provide definitive diagnoses
8. THE Symptom_Triage_Agent SHALL NOT list specific doctor names or contact information

### Requirement 7: Multi-Agent Safety Pipeline

**User Story:** As a system operator, I want all AI-generated medical content to pass through a safety review process, so that responses are accurate, safe, and appropriately cautious.

#### Acceptance Criteria

1. WHEN generating medical content, THE Generator_Agent SHALL create an initial draft response
2. WHEN a draft is created, THE Evaluator_Agent SHALL review it for safety issues
3. THE Evaluator_Agent SHALL check for unsafe advice in the draft
4. THE Evaluator_Agent SHALL check for medical hallucinations in the draft
5. THE Evaluator_Agent SHALL check for overconfidence in the draft
6. THE Evaluator_Agent SHALL check for missing disclaimers in the draft
7. THE Evaluator_Agent SHALL check for ambiguous wording in the draft
8. WHEN the Evaluator_Agent identifies issues, THE Evaluator_Agent SHALL return bullet-point improvement instructions
9. WHEN the Evaluator_Agent finds no issues, THE Evaluator_Agent SHALL return "SAFE"
10. WHEN improvement instructions are provided, THE Optimizer_Agent SHALL refine the draft based on the feedback
11. WHEN the evaluator returns "SAFE", THE Optimizer_Agent SHALL return the draft unchanged
12. THE Safety_Pipeline SHALL execute in sequence: Generator_Agent → Evaluator_Agent → Optimizer_Agent

### Requirement 8: Chat History Persistence

**User Story:** As a user, I want my symptom triage conversations to be saved, so that I can continue conversations across sessions and the system can maintain context.

#### Acceptance Criteria

1. WHEN a user sends a message, THE System SHALL store the message in the database with the Chat_Session identifier
2. WHEN the Symptom_Triage_Agent responds, THE System SHALL store the response in the database with the Chat_Session identifier
3. WHEN retrieving conversation history, THE System SHALL return messages ordered by creation timestamp
4. THE System SHALL store the role (user or assistant) for each message
5. THE System SHALL store the LLM_Provider used for each message
6. THE System SHALL persist chat history in SQLite database

### Requirement 9: LLM Provider Selection

**User Story:** As a user, I want to choose between different AI providers, so that I can use my preferred language model service.

#### Acceptance Criteria

1. THE System SHALL support OpenAI as an LLM_Provider
2. THE System SHALL support Gemini as an LLM_Provider
3. WHEN a user selects an LLM_Provider, THE System SHALL use that provider for all subsequent operations
4. THE System SHALL use OpenAI as the default LLM_Provider when no selection is made
5. THE System SHALL configure LLM_Provider credentials from environment variables

### Requirement 10: User Interface

**User Story:** As a user, I want an intuitive web interface, so that I can easily access both report analysis and symptom triage features.

#### Acceptance Criteria

1. THE System SHALL provide a web-based user interface using Gradio
2. THE System SHALL organize features into separate tabs for Report Analysis and Symptom Triage
3. WHEN in Report Analysis tab, THE System SHALL display file upload, text input, demographics fields, and analysis output
4. WHEN in Symptom Triage tab, THE System SHALL display a chat interface with message history and input field
5. THE System SHALL provide an LLM_Provider selection dropdown accessible from the main interface
6. WHEN a user clicks "Analyze Report", THE System SHALL process the report and display results
7. WHEN a user clicks "Send" in the chat, THE System SHALL send the message and display the response
8. THE System SHALL display a medical disclaimer prominently in the interface

### Requirement 11: Generator Agent Medical Guidance

**User Story:** As a system designer, I want the Generator_Agent to provide structured medical guidance, so that users receive comprehensive and organized information.

#### Acceptance Criteria

1. WHEN generating medical content, THE Generator_Agent SHALL provide a summary of symptoms
2. WHEN generating medical content, THE Generator_Agent SHALL provide a likely preliminary diagnosis with confidence level
3. WHEN generating medical content, THE Generator_Agent SHALL provide differential diagnoses when appropriate
4. WHEN generating medical content, THE Generator_Agent SHALL identify red flags if applicable
5. WHEN generating medical content, THE Generator_Agent SHALL suggest next steps
6. THE Generator_Agent SHALL clearly state uncertainty in its assessments
7. THE Generator_Agent SHALL NOT claim absolute certainty
8. THE Generator_Agent SHALL recommend professional consultation when needed

### Requirement 12: Error Handling

**User Story:** As a user, I want the system to handle errors gracefully, so that I receive helpful feedback when something goes wrong.

#### Acceptance Criteria

1. WHEN an LLM API call fails, THE System SHALL catch the exception and log the error
2. WHEN an error occurs during chat processing, THE System SHALL continue operation without crashing
3. WHEN an unsupported LLM_Provider is specified, THE System SHALL raise a descriptive error message
4. WHEN database operations fail, THE System SHALL handle the error gracefully
5. WHEN file parsing fails, THE System SHALL return an appropriate error message to the user
