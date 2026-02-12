# Design Document: Smart Health Navigator

## Overview

The Smart Health Navigator is a Python-based web application that provides AI-powered medical report analysis and symptom triage capabilities. The system employs a multi-agent architecture with three specialized agents (Generator, Evaluator, Optimizer) working in a pipeline to ensure safe, accurate, and responsible medical information delivery.

The architecture follows a modular design with clear separation of concerns:
- **Features Layer**: High-level feature implementations (report analysis, symptom triage)
- **Agents Layer**: Specialized AI agents for content generation, evaluation, and optimization
- **Pipelines Layer**: Orchestration logic using LangGraph for agent coordination
- **Services Layer**: Business logic for chat management
- **Storage Layer**: SQLite-based persistence for chat history
- **LLM Layer**: Abstraction over multiple language model providers
- **UI Layer**: Gradio-based web interface

## Architecture

### System Architecture Diagram

```mermaid
graph TB
    UI[Gradio UI Layer]
    
    subgraph Features
        RA[Report Analysis]
        ST[Symptom Triage]
    end
    
    subgraph Services
        CS[Chat Service]
    end
    
    subgraph Pipelines
        LG[LangGraph Pipeline]
        EO[Evaluator-Optimizer Pipeline]
    end
    
    subgraph Agents
        GEN[Generator Agent]
        EVAL[Evaluator Agent]
        OPT[Optimizer Agent]
    end
    
    subgraph LLM
        FACT[LLM Factory]
        OAI[OpenAI Client]
        GEM[Gemini Client]
    end
    
    subgraph Storage
        DB[(SQLite Database)]
        STORE[SQLite Store]
    end
    
    UI --> RA
    UI --> ST
    ST --> CS
    CS --> EO
    CS --> STORE
    RA --> LG
    LG --> GEN
    LG --> EVAL
    LG --> OPT
    EO --> GEN
    EO --> EVAL
    EO --> OPT
    GEN --> FACT
    EVAL --> FACT
    OPT --> FACT
    FACT --> OAI
    FACT --> GEM
    STORE --> DB
```

### Multi-Agent Safety Pipeline

The system uses a three-stage pipeline to ensure all medical content is safe and accurate:

```mermaid
stateDiagram-v2
    [*] --> Generator
    Generator --> Evaluator: Draft Response
    Evaluator --> Optimizer: Feedback
    Optimizer --> [*]: Final Response
    
    note right of Generator
        Creates initial medical
        response with structured
        guidance
    end note
    
    note right of Evaluator
        Reviews for safety issues:
        - Unsafe advice
        - Hallucinations
        - Overconfidence
        - Missing disclaimers
        - Ambiguous wording
    end note
    
    note right of Optimizer
        Refines response based
        on feedback or returns
        draft if marked "SAFE"
    end note
```

### Symptom Triage State Machine

```mermaid
stateDiagram-v2
    [*] --> Questioning
    Questioning --> Questioning: Need more info (max 3-4 questions)
    Questioning --> AskLocation: Sufficient symptoms gathered
    AskLocation --> Recommendation: Location provided
    Recommendation --> [*]: Specialist identified
    
    note right of Questioning
        Ask ONE relevant
        follow-up question
        about symptoms
    end note
    
    note right of AskLocation
        Request user's city
        for specialist search
    end note
    
    note right of Recommendation
        Identify specialist type
        (no specific doctors)
    end note
```

## Components and Interfaces

### 1. Report Analysis Feature

**Module**: `features/report_analysis.py`

**Key Functions**:

```python
def extract_report_text(file) -> str:
    """
    Extract text from uploaded medical report file.
    Currently a placeholder for OCR/parsing logic.
    
    Args:
        file: Uploaded file object
        
    Returns:
        Extracted text content
    """

def analyze_report(
    file,
    text_input: str,
    demographics: Dict[str, str],
    provider: str
) -> Dict:
    """
    Analyze medical report using multi-agent pipeline.
    
    Args:
        file: Uploaded report file
        text_input: Direct text input (takes priority over file)
        demographics: Patient info (age, height, weight, gender)
        provider: LLM provider ("openai" or "gemini")
        
    Returns:
        {
            "analysis": str,  # Final analysis with disclaimers
            "disclaimers": List[str]  # Medical and data disclaimers
        }
    """
```

**Design Decisions**:
- Text input takes priority over file upload for flexibility
- Demographics are formatted as a structured string for LLM context
- Disclaimers are enforced as a safety net even if pipeline misses them
- Uses LangGraph pipeline for agent orchestration

### 2. Symptom Triage Feature

**Module**: `features/symptom_triage.py`

**Key Functions**:

```python
def triage(
    history: List[Dict],
    user_message: str,
    provider: str
) -> Dict:
    """
    Process symptom triage conversation using state machine logic.
    
    Args:
        history: List of {"role": str, "text": str} messages
        user_message: Current user input
        provider: LLM provider
        
    Returns:
        {
            "response": str,  # Agent response
            "disclaimers": List[str]  # Medical disclaimer
        }
    """
```

**Design Decisions**:
- State machine enforced through system prompt instructions
- Maximum 3-4 questions to avoid excessive back-and-forth
- No diagnosis or specific doctor recommendations (safety constraint)
- JSON-compatible structure for potential future parsing

### 3. Generator Agent

**Module**: `agents/generator.py`

**Responsibilities**:
- Create initial medical response drafts
- Provide structured guidance (symptoms summary, likely diagnosis, differentials, red flags, next steps)
- Maintain appropriate uncertainty and caution
- Format conversation history for context

**Key Function**:

```python
def generator_agent(llm, history: list) -> str:
    """
    Generate initial medical response with structured guidance.
    
    Args:
        llm: LLM client instance
        history: Conversation history
        
    Returns:
        Draft response text
    """
```

**Output Structure**:
1. Summary of symptoms
2. Likely diagnosis (with confidence level)
3. Differential diagnoses
4. Red flags (if any)
5. Suggested next steps

### 4. Evaluator Agent

**Module**: `agents/evaluator.py`

**Responsibilities**:
- Review drafts for safety and quality
- Check for unsafe advice, hallucinations, overconfidence
- Verify disclaimer presence
- Identify ambiguous wording

**Key Function**:

```python
def evaluator_agent(llm, draft: str) -> str:
    """
    Evaluate draft for safety and quality issues.
    
    Args:
        llm: LLM client instance
        draft: Generated response to evaluate
        
    Returns:
        "SAFE" if no issues, otherwise bullet-point improvements
    """
```

**Safety Checks**:
1. Unsafe advice detection
2. Medical hallucination detection
3. Overconfidence detection
4. Missing disclaimer detection
5. Ambiguous wording detection

### 5. Optimizer Agent

**Module**: `agents/optimizer.py`

**Responsibilities**:
- Refine responses based on evaluator feedback
- Maintain safety-first tone and clarity
- Preserve non-diagnostic language

**Key Function**:

```python
def optimizer_agent(llm, draft: str, feedback: str) -> str:
    """
    Optimize draft based on evaluator feedback.
    
    Args:
        llm: LLM client instance
        draft: Original draft
        feedback: Evaluator's improvement instructions or "SAFE"
        
    Returns:
        Refined response (or original if marked SAFE)
    """
```

### 6. LangGraph Pipeline

**Module**: `pipelines/langgraph_pipeline.py`

**Purpose**: Orchestrate the three-agent workflow using LangGraph's state machine

**State Definition**:

```python
class AgentState(TypedDict):
    prompt: str      # Input prompt
    provider: str    # LLM provider
    draft: str       # Generator output
    feedback: str    # Evaluator output
    final: str       # Optimizer output
```

**Graph Flow**:
```
Entry → Generator → Evaluator → Optimizer → End
```

**Key Function**:

```python
def run_langgraph(prompt: str, provider: str) -> str:
    """
    Execute the multi-agent pipeline.
    
    Args:
        prompt: Task prompt for generator
        provider: LLM provider
        
    Returns:
        Final optimized response
    """
```

### 7. Chat Service

**Module**: `services/chat_service.py`

**Responsibilities**:
- Manage chat sessions
- Coordinate with storage layer
- Execute evaluator-optimizer pipeline for chat responses

**Key Class**:

```python
class ChatService:
    def __init__(self, provider: str):
        self.provider = provider
        self.llm = get_llm_client(provider)
        self.store = SQLiteStore()
        self.pipeline = Pipeline(self.llm, provider)
    
    def chat(self, session_id: str, user_message: str) -> str:
        """
        Process chat message and return response.
        
        Args:
            session_id: Unique session identifier
            user_message: User's input
            
        Returns:
            Assistant's response
        """
```

**Flow**:
1. Save user message to database
2. Retrieve conversation history
3. Run through evaluator-optimizer pipeline
4. Save assistant response to database
5. Return response

### 8. Storage Layer

**Module**: `storage/sqlite_store.py`

**Database Schema**:

```python
class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id: int (primary key)
    session_id: str (indexed)
    role: str  # "user" or "assistant"
    content: str
    provider: str
    created_at: datetime
```

**Key Class**:

```python
class SQLiteStore:
    def save(self, session_id: str, role: str, content: str, provider: str):
        """Save message to database"""
    
    def get_history(self, session_id: str) -> List[Dict]:
        """Retrieve conversation history ordered by timestamp"""
```

### 9. LLM Abstraction Layer

**Module**: `llm/factory.py`, `llm/base.py`, `llm/openai_client.py`, `llm/gemini_client.py`

**Purpose**: Provide unified interface for multiple LLM providers

**Factory Pattern**:

```python
def get_llm_client(provider: str = DEFAULT_PROVIDER):
    """
    Get LLM client instance based on provider.
    
    Args:
        provider: "openai" or "gemini"
        
    Returns:
        LLM client instance
        
    Raises:
        ValueError: If provider is unsupported
    """
```

**Client Interface** (assumed from usage):

```python
class BaseLLMClient:
    def generate(self, prompt: str) -> str:
        """Generate response from prompt"""
```

### 10. Gradio UI

**Module**: `ui/gradio_ui.py`

**Components**:

1. **Provider Selection**: Dropdown for OpenAI/Gemini
2. **Report Analysis Tab**:
   - File upload widget
   - Text input area
   - Demographics fields (age, height, weight, gender)
   - Analyze button
   - Output display area

3. **Symptom Triage Tab**:
   - Chatbot display (conversation history)
   - Message input field
   - Send button
   - Session state management

**Key Functions**:

```python
def create_session() -> str:
    """Generate unique session ID using UUID"""

def handle_report_analysis(
    file, text_input, age, height, weight, gender, provider
) -> str:
    """Process report analysis request and return results"""

def handle_triage_chat(
    session_id: str, user_message: str, provider: str
) -> Tuple[List, str]:
    """
    Process chat message and return updated history.
    
    Returns:
        (formatted_history, cleared_input)
    """
```

## Data Models

### Chat Message

```python
{
    "id": int,
    "session_id": str,  # UUID v4
    "role": str,  # "user" | "assistant"
    "content": str,
    "provider": str,  # "openai" | "gemini"
    "created_at": datetime
}
```

### Demographics

```python
{
    "age": str,
    "height": str,  # in cm
    "weight": str,  # in kg
    "gender": str  # "Male" | "Female" | "Other"
}
```

### Report Analysis Result

```python
{
    "analysis": str,  # Complete analysis with disclaimers
    "disclaimers": List[str]  # [MEDICAL_DISCLAIMER, DATA_DISCLAIMER]
}
```

### Triage Result

```python
{
    "response": str,  # Agent response
    "disclaimers": List[str]  # [MEDICAL_DISCLAIMER]
}
```

### Agent State (LangGraph)

```python
{
    "prompt": str,
    "provider": str,
    "draft": str,
    "feedback": str,
    "final": str
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Report Input Prioritization

*For any* report analysis request with both file and text input provided, the system should use the text input and ignore the file content.

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Demographics Formatting with Defaults

*For any* demographics dictionary with missing fields, the formatted demographics string should contain "Not specified" for each missing field.

**Validates: Requirements 2.5**

### Property 3: Medical Disclaimer Presence

*For any* medical analysis or triage response generated by the system, the final output should contain the medical disclaimer text.

**Validates: Requirements 4.1, 4.2, 4.3**

### Property 4: Session Identifier Uniqueness

*For any* set of newly created chat sessions, all session identifiers should be unique (no duplicates).

**Validates: Requirements 5.1**

### Property 5: Conversation Context Preservation

*For any* chat session with multiple messages, when retrieving history, the system should return all messages in the order they were created, preserving the complete conversation context.

**Validates: Requirements 5.3, 8.3**

### Property 6: Optimizer SAFE Passthrough

*For any* draft response, when the evaluator returns "SAFE" as feedback, the optimizer should return the draft unchanged (identity function).

**Validates: Requirements 7.11**

### Property 7: Message Storage Completeness

*For any* message saved to the database, the stored record should contain all required fields: session_id, role, content, provider, and created_at timestamp.

**Validates: Requirements 8.1, 8.2, 8.4, 8.5**

### Property 8: Provider Consistency

*For any* chat service instance initialized with a specific LLM provider, all operations within that instance should use the same provider consistently.

**Validates: Requirements 9.3**

### Property 9: Error Handling Resilience

*For any* error condition (API failure, database error, invalid provider, parsing failure), the system should catch the exception, handle it gracefully without crashing, and provide appropriate error feedback.

**Validates: Requirements 12.1, 12.2, 12.3, 12.4, 12.5**

## Error Handling

### Error Categories

1. **LLM API Errors**
   - Network failures
   - Rate limiting
   - Invalid API keys
   - Model unavailability

2. **Database Errors**
   - Connection failures
   - Write failures
   - Query failures
   - Schema issues

3. **Input Validation Errors**
   - Invalid provider selection
   - Malformed file uploads
   - Missing required fields

4. **Processing Errors**
   - File parsing failures
   - Text extraction errors
   - Pipeline execution failures

### Error Handling Strategy

**Graceful Degradation**:
- Catch all exceptions at service boundaries
- Log errors with sufficient context for debugging
- Return user-friendly error messages
- Continue operation when possible (don't crash)

**Error Logging**:
```python
try:
    response = self.pipeline.run(history)
except Exception as e:
    print("Error:", e)  # Current implementation
    # Enhancement: Use proper logging framework
```

**User Feedback**:
- Display clear error messages in UI
- Avoid exposing internal implementation details
- Provide actionable guidance when possible

**Fallback Mechanisms**:
- Disclaimer enforcement as safety net (even if pipeline fails)
- Default provider selection (OpenAI)
- Empty string handling for missing inputs

### Error Recovery

**Retry Logic** (Enhancement Opportunity):
- Implement exponential backoff for transient API failures
- Retry database operations on connection errors
- Circuit breaker pattern for repeated failures

**State Recovery**:
- Chat sessions persist across errors
- Database transactions ensure consistency
- No partial state corruption

## Testing Strategy

### Dual Testing Approach

The system requires both unit tests and property-based tests for comprehensive coverage:

**Unit Tests**: Focus on specific examples, edge cases, and integration points
- Verify disclaimer constants contain required text
- Test pipeline execution order (Generator → Evaluator → Optimizer)
- Verify LLM factory returns correct client types
- Test UI component initialization
- Verify database schema and table creation
- Test session ID generation format (UUID v4)
- Test empty input handling (edge case)
- Integration tests for UI interactions

**Property-Based Tests**: Verify universal properties across all inputs
- Test input prioritization with random file/text combinations
- Test demographics formatting with random missing fields
- Test disclaimer presence with random inputs
- Test session uniqueness with large sets of generated sessions
- Test conversation context preservation with random message sequences
- Test optimizer SAFE passthrough with random drafts
- Test message storage completeness with random messages
- Test provider consistency across random operations
- Test error handling with simulated random failures

### Property-Based Testing Configuration

**Framework**: Use `hypothesis` library for Python property-based testing

**Configuration**:
- Minimum 100 iterations per property test
- Each test must reference its design document property
- Tag format: `# Feature: smart-health-navigator, Property {number}: {property_text}`

**Example Test Structure**:

```python
from hypothesis import given, strategies as st
import pytest

# Feature: smart-health-navigator, Property 1: Report Input Prioritization
@given(
    file=st.text(),
    text_input=st.text(min_size=1),
    demographics=st.fixed_dictionaries({
        "age": st.text(),
        "height": st.text(),
        "weight": st.text(),
        "gender": st.sampled_from(["Male", "Female", "Other"])
    }),
    provider=st.sampled_from(["openai", "gemini"])
)
def test_text_input_priority(file, text_input, demographics, provider):
    """Property 1: Text input should be prioritized over file"""
    # Test implementation
    pass
```

### Test Coverage Goals

**Core Functionality**:
- Report analysis pipeline: 90%+ coverage
- Symptom triage logic: 90%+ coverage
- Agent implementations: 85%+ coverage
- Storage layer: 95%+ coverage
- LLM factory: 100% coverage

**Integration Points**:
- UI handlers: 80%+ coverage
- Service layer: 90%+ coverage
- Pipeline orchestration: 90%+ coverage

**Error Paths**:
- Exception handling: 85%+ coverage
- Fallback mechanisms: 90%+ coverage

### Testing Priorities

1. **Critical Path**: Safety pipeline execution and disclaimer enforcement
2. **Data Integrity**: Message storage and retrieval accuracy
3. **Error Resilience**: Graceful handling of all error conditions
4. **Input Validation**: Proper handling of edge cases and invalid inputs
5. **State Management**: Session consistency and context preservation

## Enhancement Opportunities

### 1. OCR Implementation

**Current State**: Placeholder function for file text extraction

**Enhancement**:
- Integrate OCR library (Tesseract, Google Cloud Vision, AWS Textract)
- Support multiple file formats (PDF, JPG, PNG)
- Handle multi-page documents
- Extract structured data (tables, charts)

### 2. Structured Output Parsing

**Current State**: LLM outputs are free-form text

**Enhancement**:
- Use JSON mode or structured output from LLMs
- Parse state machine states explicitly
- Extract specialist recommendations programmatically
- Enable better error handling and validation

### 3. Doctor Search Integration

**Current State**: System recommends specialist types only

**Enhancement**:
- Integrate with doctor search APIs (Healthgrades, Zocdoc)
- Provide actual doctor listings with contact information
- Filter by location, insurance, availability
- Include ratings and reviews

### 4. Advanced Error Handling

**Current State**: Basic exception catching with print statements

**Enhancement**:
- Implement proper logging framework (structlog, loguru)
- Add retry logic with exponential backoff
- Implement circuit breaker pattern
- Add error monitoring and alerting (Sentry, Datadog)

### 5. Conversation Export

**Current State**: Chat history stored but not exportable

**Enhancement**:
- Export conversations as PDF or text
- Include timestamps and metadata
- Generate summary reports
- Email or download functionality

### 6. Multi-Language Support

**Current State**: English only

**Enhancement**:
- Support multiple languages for UI and responses
- Translate medical terminology accurately
- Locale-specific specialist recommendations

### 7. Report Comparison

**Current State**: Single report analysis only

**Enhancement**:
- Compare multiple reports over time
- Track metric trends (improving/declining)
- Visualize changes with charts
- Alert on significant changes

### 8. Authentication and User Accounts

**Current State**: Anonymous sessions

**Enhancement**:
- User registration and login
- Personal health history storage
- Secure data encryption
- HIPAA compliance considerations

### 9. Mobile Application

**Current State**: Web interface only

**Enhancement**:
- Native mobile apps (iOS, Android)
- Camera integration for report capture
- Push notifications for reminders
- Offline mode support

### 10. Advanced Analytics

**Current State**: Basic report analysis

**Enhancement**:
- Predictive health insights
- Risk factor identification
- Personalized health recommendations
- Integration with wearable devices

## Security Considerations

### Data Privacy

- **PHI Protection**: Medical reports contain Protected Health Information
- **Encryption**: Implement encryption at rest and in transit
- **Access Control**: Implement proper authentication and authorization
- **Data Retention**: Define and enforce data retention policies
- **Anonymization**: Consider anonymizing data for analytics

### API Security

- **Key Management**: Secure storage of LLM API keys (use secrets manager)
- **Rate Limiting**: Implement rate limiting to prevent abuse
- **Input Validation**: Sanitize all user inputs
- **Output Filtering**: Prevent injection attacks

### Compliance

- **HIPAA**: Consider HIPAA compliance requirements for US healthcare data
- **GDPR**: Implement GDPR requirements for EU users
- **Audit Logging**: Log all access to sensitive data
- **Consent Management**: Obtain and track user consent

## Performance Considerations

### Response Times

- **Report Analysis**: Target < 10 seconds for typical report
- **Chat Response**: Target < 5 seconds for triage messages
- **UI Responsiveness**: Target < 100ms for UI interactions

### Optimization Strategies

- **Caching**: Cache LLM responses for identical inputs
- **Async Processing**: Use async/await for I/O operations
- **Connection Pooling**: Reuse database connections
- **Batch Processing**: Process multiple reports in parallel

### Scalability

- **Horizontal Scaling**: Design for multiple application instances
- **Database Scaling**: Consider PostgreSQL for production
- **Load Balancing**: Distribute traffic across instances
- **Queue System**: Use message queue for async processing (Celery, RabbitMQ)

## Deployment Considerations

### Environment Configuration

- **Environment Variables**: All secrets and config via environment
- **Configuration Management**: Use .env files for local, secrets manager for production
- **Multi-Environment**: Support dev, staging, production environments

### Infrastructure

- **Containerization**: Docker containers for consistent deployment
- **Orchestration**: Kubernetes for production orchestration
- **Monitoring**: Application and infrastructure monitoring
- **Logging**: Centralized logging system

### CI/CD Pipeline

- **Automated Testing**: Run all tests on every commit
- **Code Quality**: Linting, type checking, security scanning
- **Automated Deployment**: Deploy to staging on merge, production on release
- **Rollback Strategy**: Quick rollback capability for failed deployments

## Maintenance and Monitoring

### Health Checks

- **Application Health**: Endpoint for health status
- **Database Health**: Verify database connectivity
- **LLM Provider Health**: Check API availability
- **Dependency Health**: Monitor third-party services

### Metrics

- **Usage Metrics**: Track feature usage, user engagement
- **Performance Metrics**: Response times, error rates
- **Business Metrics**: Reports analyzed, conversations completed
- **Cost Metrics**: LLM API usage and costs

### Alerting

- **Error Rate Alerts**: Alert on elevated error rates
- **Performance Alerts**: Alert on slow response times
- **Availability Alerts**: Alert on service downtime
- **Cost Alerts**: Alert on unexpected cost increases
