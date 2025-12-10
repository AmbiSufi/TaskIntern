# Home Assignment: E-Commerce Order Management System with AI Tools

## Getting Started

**IMPORTANT**: Before starting this assignment, please complete the setup process:
1. Read the [SETUP.md](SETUP.md) file for detailed environment setup instructions
2. Obtain required API keys (Groq and Telegram Bot)
3. Configure your `.env` file
4. Verify the bot runs successfully with `python app.py`

## Project Overview

You are tasked with extending the existing Telegram Bot + Groq AI system to handle e-commerce order management. The goal is to implement a comprehensive order issue resolution system that can intelligently handle customer inquiries and automate common support tasks.

## Available Databases

You have access to the following SQLite databases in the `databases/` directory:

1. **ecommerce_orders.db** - Brazilian e-commerce dataset containing:
   - `olist_customers_dataset` - Customer information
   - `olist_orders_dataset` - Order details and status
   - `olist_order_items_dataset` - Individual items in orders
   - `olist_order_payments_dataset` - Payment information
   - `olist_products_dataset` - Product catalog
   - `olist_sellers_dataset` - Seller information

2. **ecommerce_customers.db** - Customer demographics containing:
   - `ecommerce_customers` - Customer profiles with spending patterns

3. **support_tickets.db** - Support ticket system containing:
   - `customer_support_tickets` - Historical ticket data

4. **multilingual_tickets.db** - Multi-language support containing:
   - `all_tickets` - Support tickets in multiple languages

## Assignment Tasks

### Task 1: Implement LangChain Tools in GroqLocal Class

Extend the `GroqLocal` class in `service/ai_service.py` to include LangChain tools for order management. Each tool should be a properly structured function that the LLM can call.

#### Required Tools to Implement:

##### 1.1 Order Tracking Tools

**a) lookup_order_status**
- **Purpose:** Check current status of an order
- **Inputs:** `order_id` (required) or `customer_id` (optional)
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`, `olist_order_items_dataset`
- **Return:** Order status, purchase date, delivery status, estimated delivery date

**b) track_shipment**
- **Purpose:** Get detailed shipment tracking information
- **Inputs:** `order_id`
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`
- **Return:** Shipment status, carrier info, current location (simulated)

**c) check_order_not_received**
- **Purpose:** Verify if an order is overdue for delivery
- **Inputs:** `order_id`
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`
- **Return:** Boolean indicating if overdue, days overdue, recommended action

##### 1.2 Order Modification Tools

**d) cancel_order**
- **Purpose:** Cancel an order if still possible
- **Inputs:** `order_id`, `customer_id`, `reason`
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`, `olist_order_payments_dataset`
- **Return:** Success/failure, refund amount if applicable

**e) update_delivery_address**
- **Purpose:** Modify delivery address before shipment
- **Inputs:** `order_id`, `new_address` (dict with fields)
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`, `olist_customers_dataset`
- **Return:** Success/failure, validation errors

**f) check_order_edit_window**
- **Purpose:** Determine if order can still be modified
- **Inputs:** `order_id`
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`
- **Return:** Boolean, time remaining for edits

##### 1.3 Issue Resolution Tools

**g) report_issue**
- **Purpose:** Create a support ticket for order issues
- **Inputs:** `order_id`, `customer_id`, `issue_type`, `description`
- **Database:** `support_tickets.db`
- **Tables:** `customer_support_tickets`
- **Return:** Ticket ID, estimated resolution time

**h) process_refund**
- **Purpose:** Initiate refund for an order or item
- **Inputs:** `order_id`, `item_id` (optional), `reason`, `amount`
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_order_payments_dataset`, `olist_order_items_dataset`
- **Return:** Refund status, transaction ID

**i) get_order_history**
- **Purpose:** Retrieve customer's order history
- **Inputs:** `customer_id`, `limit` (default 10)
- **Database:** `ecommerce_orders.db`
- **Tables:** `olist_orders_dataset`, `olist_customers_dataset`
- **Return:** List of recent orders with status

##### 1.4 Analytics Tools

**j) analyze_customer_value**
- **Purpose:** Calculate customer lifetime value and segment
- **Inputs:** `customer_id`
- **Database:** `ecommerce_customers.db`, `ecommerce_orders.db`
- **Tables:** `ecommerce_customers`, `olist_orders_dataset`
- **Return:** CLV, customer segment, recommendations

### Task 2: Implement Two-Level Issue Resolution System

Create an intelligent issue resolution system that handles customer problems at two escalation levels. The system should automatically determine the appropriate level based on issue complexity.

#### Resolution Levels:

##### Level 1: Automated Resolution (Instant)
- **Scope:**
  - Simple queries (order status, tracking info)
  - Standard information requests (policies, FAQs)
  - Order history lookups
  - Basic order modifications within edit window
- **Tools Used:** `lookup_order_status`, `track_shipment`, `get_order_history`, `check_order_edit_window`
- **Response Time:** Immediate
- **Characteristics:**
  - No human intervention needed
  - Direct tool execution
  - Clear, definitive answers

##### Level 2: Escalated Support (Requires Review)
- **Scope:**
  - Order cancellations and refunds
  - Address changes after processing
  - Payment issues and disputes
  - Product complaints (damaged, wrong item)
  - High-value transactions (>$100)
  - VIP customers (based on CLV analysis)
- **Tools Used:** `cancel_order`, `update_delivery_address`, `process_refund`, `report_issue`, `analyze_customer_value`
- **Response Time:** Acknowledged immediately, resolved within 30 minutes
- **Characteristics:**
  - Requires validation checks
  - May need approval simulation
  - Creates support tickets for tracking

#### Implementation Requirements:

1. **Issue Classification System:**
   - Implement a method to classify incoming issues by severity
   - Use customer history and value to influence classification
   - Consider issue type, monetary value, and customer sentiment

2. **Automatic Escalation Logic:**
   - Implement a method to determine resolution level (1 or 2)
   - Consider issue type, customer value, and transaction amount
   - Return the level and reason for selection

3. **Context Management:**
   - Maintain conversation context across escalation levels
   - Store issue history in database
   - Track resolution attempts and outcomes

4. **Response Templates:**
   - Create appropriate response templates for each level
   - Include empathy statements for higher levels
   - Provide clear timelines and expectations

### Task 3: Integration and Testing

#### 3.1 Update System Prompt
Modify `system_prompt.txt` to include:
- E-commerce domain expertise
- Customer service best practices
- Tool usage instructions
- Escalation guidelines

#### 3.2 Implement Tool Registration
Register all tools with LangChain in the `GroqLocal` class. Ensure proper integration with the existing conversation flow.

#### 3.3 Create Test Scenarios
Implement test cases for both resolution levels:

1. **Level 1 Test:** Customer asks "Where is my order #123?"
2. **Level 1 Test:** Customer asks "Show me my last 5 orders"
3. **Level 2 Test:** Customer wants to cancel order and get refund
4. **Level 2 Test:** Customer reports receiving damaged items worth $200

### Task 4: Documentation

#### 4.1 Update README.md
- Document all new tools and their usage
- Explain the multi-level resolution system
- Provide examples of customer interactions

#### 4.2 Create TOOLS.md
Document each tool with:
- Purpose and use cases
- Input parameters and validation
- Database queries used
- Expected output format
- Error handling

#### 4.3 Create RESOLUTION_LEVELS.md
Document the resolution system:
- Level criteria and thresholds
- Escalation triggers
- SLA for each level
- Example conversations

## Evaluation Criteria

Your submission will be evaluated on:

1. **Code Quality (30%)**
   - Clean, readable, and well-documented code
   - Proper error handling and validation
   - Efficient database queries
   - Following Python best practices

2. **Tool Implementation (25%)**
   - Correctness of tool implementations
   - Appropriate use of LangChain
   - Integration with existing GroqLocal class
   - Database interaction efficiency

3. **Resolution System Design (25%)**
   - Logical level determination
   - Smooth escalation flow
   - Customer experience consideration
   - Handling edge cases

4. **Testing & Documentation (20%)**
   - Comprehensive test coverage
   - Clear documentation
   - Usage examples
   - Setup instructions

## Submission Requirements

1. All code should be in the `1/` directory
2. Maintain the existing project structure
3. Include a `SOLUTION.md` file explaining your approach
4. Ensure the bot can be run with: `python app.py`
5. Include sample database queries in `queries.sql`

## Bonus Points

- Implement sentiment analysis for automatic escalation
- Add multi-language support using multilingual_tickets.db
- Create a dashboard for monitoring resolution metrics
- Implement predictive issue detection
- Add voice note support in Telegram bot

## Time Estimate

This assignment should take approximately 4-6 hours to complete:
- Tool implementation: 2-3 hours
- Resolution system: 1-2 hours
- Testing and documentation: 1 hour

## Questions?

If you have any questions about the requirements, please document your assumptions in `ASSUMPTIONS.md` and proceed with your best interpretation.

Good luck!