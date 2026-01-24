# Agent Page Product Specification

## Overview
This document specifies the design and functionality of Agent-related pages in the frontend application. The Agent system allows users to configure and run an AI agent for generating or improving trading strategies.

## Pages Overview

The Agent feature consists of two main pages:

1. **Agent Sessions List Page**: Displays all agent run sessions from the database
2. **Agent Page**: Configuration and execution page for running the agent

## Page Locations
- **Agent Sessions List**: New page in the `ui/` frontend application
- **Agent Page**: New page in the `ui/` frontend application
- **Routes**: To be determined during implementation

## Agent Sessions List Page

### Navigation
- **Entry Point**: Side menu navigation
- **Purpose**: View all agent run sessions and create new strategy sessions

### Page Layout

#### Header Section
- **Title**: "Agent Sessions"
- **Action Button**: "Create New Strategy" button (similar to "Create Market Data" button)
  - **Position**: Top right of the page
  - **Style**: Primary button
  - **Behavior**: Navigates to Agent Page with `new_strategy` scenario

#### List Section
Displays a table or list of all agent sessions from the database. Each session row should display:

- **Session ID**: Unique identifier for the session
- **Status**: Current status of the session (e.g., "pending", "completed", "failed")
  - **Visual Indicator**: Color-coded badge (green for completed, red for failed, yellow for pending)
- **Number of Runs**: Total number of runs executed in this session
- **Created At**: Timestamp when the session was created
- **Updated At**: Timestamp when the session was last updated
- **Trial ID**: Optional reference to the trial that initiated this session (if applicable)
- **Actions**:
  - **"Rerun" Button**: Similar to the "AI" button in the experiments page
    - **Position**: In the actions column of each session row
    - **Style**: Icon button or text button (to match experiments page style)
    - **Behavior**: Navigates to Agent Page to add a new run to this existing session
    - **Context**: Passes the existing `session_id`
  - **"Details" Button**:
    - **Position**: In the actions column of each session row
    - **Style**: Button with red color styling
    - **Label**: "Details"
    - **Behavior**: Currently no action (placeholder for future functionality)
  - May include additional action buttons (view, edit, delete, etc.)

#### Additional Features
- **Refresh Button**: Manual refresh of the session list
- **Loading State**: Show loading indicator while fetching sessions
- **Empty State**: Message when no sessions exist
- **Error State**: Display error message if session fetch fails

### Data Source
- **API Endpoint**: `/api/agent/sessions/` (GET request)
- **Data Model**: `AgentSessionsModel` containing:
  - `id`: Session identifier
  - `scenario`: Session scenario (`new_strategy` or `existing_strategy`)
  - `status`: Session status
  - `number_of_runs`: Count of runs in session
  - `current_code`: Current generated code (if any)
  - `trial_id`: Associated trial ID (if from existing strategy scenario)
  - `created_at`: Creation timestamp
  - `updated_at`: Last update timestamp

## Agent Page

### Session Context

An agent run can be associated with either:
1. **New Session**: A new session will be created when the agent is run
2. **Existing Session**: The run will be added to an existing session (identified by `session_id`)

The session context is displayed below the scenario banner to make it clear to the user whether they are creating a new session or adding a run to an existing session.

### Navigation Scenarios

#### Scenario 1: New Strategy (New Session)
- **Entry Point**: Agent Sessions List Page → "Create New Strategy" button
- **Scenario Type**: `new_strategy`
- **Session Context**: New session (will be created on run)
- **Purpose**: Create a new trading strategy from scratch using the AI agent
- **Session Display**: Shows "New Session" or similar indicator below the banner

#### Scenario 2: Existing Strategy (New Session)
- **Entry Point**: Experiments page → "AI" button next to a trial
- **Scenario Type**: `existing_strategy`
- **Session Context**: New session (will be created on run)
- **Purpose**: Improve or fix an existing strategy based on trial results
- **Context**: The page receives information about the trial (success/failure status, trial ID)
- **Session Display**: Shows "New Session" or similar indicator below the banner

#### Scenario 3: Add Run to Existing Session
- **Entry Point**: Agent Sessions List Page → "AI" button on a session row
- **Scenario Type**: Determined by the existing session (`session.scenario`)
- **Session Context**: Existing session (identified by `session_id`)
- **Purpose**: Add an additional run to an existing agent session
- **Context**: The page receives the existing `session_id`
- **Session Display**: Shows existing session information (Session ID, current run number) below the banner

## Page Layout

### Banner Section
The banner appears at the top of the page and displays contextual information based on the scenario.

#### New Strategy Banner
- **Text**: "New Strategy"
- **Color**: Blue
- **Position**: Top of page, full width

#### Existing Strategy Banner
- **Text**: "Existing Strategy" (optionally include the trial ID, e.g. "Existing Strategy — Trial <trial_id>")
- **Color**:
  - **Red**: If the trial that led to this page was failed
  - **Green**: If the trial that led to this page was successful
- **Position**: Top of page, full width

### Session Information Section
Located directly below the scenario banner, this section displays the session context.

#### New Session Display
- **Text**: "New Session" or "Creating new session"
- **Purpose**: Indicates that a new session will be created when the agent is run
- **Displayed When**:
  - Clicking "Create New Strategy" button
  - Clicking "AI" button from experiments page

#### Existing Session Display
- **Text**: Shows session information
- **Content**:
  - Session ID (or truncated version)
  - Current run number (e.g., "Run #3")
  - Total number of previous runs
  - Optional: Session status
- **Purpose**: Indicates that this run will be added to an existing session
- **Displayed When**: Clicking "AI" button on a session row in the Agent Sessions List

### Main Content Section

The main content area is divided into three sections:

#### Section 1: LLM Configuration
- **LLM Model Dropdown**
  - **Type**: Dropdown/Select component
  - **Options**:
    - "gpt-5-nano" (OpenAI)
    - "mock-model" (Mock - for testing)
  - **Default**: First available option (typically "gpt-5-nano")
  - **Required**: Yes
  - **Purpose**: Select the language model to use for code generation

- **Temperature Field**
  - **Type**: Text input field (numeric)
  - **Default**: 0.2
  - **Validation**:
    - Must be a number
    - Must be between 0 and 2 (inclusive)
  - **Required**: Yes
  - **Purpose**: Control the creativity/randomness of the LLM output

#### Section 2: Instructions
- **Investment Committee Instructions**
  - **Type**: Open text field (multi-line textarea)
  - **Required**: Optional
  - **Purpose**: Provide high-level investment guidance and context for the investment committee process
  - **Placeholder**: Optional placeholder text to guide users

- **User Instructions**
  - **Type**: Open text field (multi-line textarea)
  - **Required**: Optional (but required for subsequent runs)
  - **Purpose**: Provide specific instructions for the agent about what to generate or modify
  - **Placeholder**: Optional placeholder text to guide users

#### Section 3: Action
- **Run Agent Button**
  - **Type**: Primary action button
  - **Label**: "Run Agent"
  - **Position**: Below the instructions section
  - **Behavior**:
    - Triggers the agent execution
    - Should show loading state during execution
    - Navigates to results/status page or shows results inline (to be determined)

#### Results Display (Agent Run Output)
When displaying the returned strategy code after an agent run:
- **Presentation**: Render the code in a reusable “terminal/IDE-style” viewer (dark background, monospace, scrollable, similar UX to how trial logs are rendered on the dashboard).
- **Reusability**: This viewer must be implemented as a reusable UI component so it can also be used later on the Strategy page and an Agent details subpage.
- **Behavior**:
  - Supports long content with vertical scrolling (fixed min/max height).
  - Preserves whitespace and line breaks (pre-wrap).
  - Optional: provide a “Copy” action.

## Data Requirements

### Agent Sessions List Page
- **Fetched Data**: List of `AgentSessionsModel` objects from `/api/agent/sessions/`
- **Display Fields**:
  - Session ID
  - Status (with color coding)
  - Number of runs
  - Created at timestamp
  - Updated at timestamp
  - Trial ID (if applicable)

### Agent Page Input Data

#### New Session Cases
When creating a new session (from "Create New Strategy" button or experiments page "AI" button):
- **Session ID**: Will be generated when the agent is run (not provided)
- **Run Number**: Will be 1 (first run in new session)
- **Additional Data** (for existing strategy scenario only):
  - Trial status (success/failure)
  - Trial ID (for reference)

#### Existing Session Case
When adding a run to an existing session (from "AI" button on session row):
- **Session ID**: Provided from the selected session
- **Run Number**: Calculated as `number_of_runs + 1` from the existing session

### Agent Page Form Data
The form collects the following data:
- `llm_model`: Selected model from dropdown
- `temperature`: Numeric value (0-2)
- `investment_committee_instructions`: Optional text
- `user_instructions`: Optional text
- `scenario`:
  - **New Session**: Required; either `"new_strategy"` or `"existing_strategy"`
  - **Existing Session**: Must NOT be provided; scenario is retrieved from the session
- `session_id`:
  - **New Session**: `null` or omitted (will be generated on run)
  - **Existing Session**: Provided session identifier

## Validation Rules

1. **LLM Model**: Must be selected from the supported models list
2. **Temperature**:
   - Must be a valid number
   - Must be between 0 and 2 (inclusive)
3. **Instructions**:
   - For new strategy (first run in new session): At least one of `investment_committee_instructions` or `user_instructions` must be provided
   - For existing strategy: `user_instructions` is mandatory
   - For subsequent runs (adding to existing session): `user_instructions` is mandatory
4. **Scenario**: Must be either "new_strategy" or "existing_strategy"
5. **Scenario vs Session**:
   - If `session_id` is **not provided** (new session): `scenario` is **required**
   - If `session_id` **is provided** (existing session): `scenario` is **forbidden** (scenario comes from the session)
