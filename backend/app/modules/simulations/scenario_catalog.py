
SCENARIOS = {
    "nexatech-login-outage": {
        "career_slug": "software-engineer",
        "career": "Software Engineer",
        "title": "The NexaTech Login Outage",
        "description": "Investigate a production login outage at a growing technology company.",
        "steps": {
            1: {
                "title": "Investigate the incident",
                "message": (
                    "It is 10:15 AM at NexaTech. Your manager Sarah reports "
                    "that 38% of login attempts are failing and response times "
                    "have increased to 2.8 seconds. Investigate the cause. "
                    "Do not make production changes until we understand what is happening."
                ),
                "evidence": {
                    "incident_report": {
                        "title": "Production Incident Report",
                        "status": "Investigating",
                        "severity": "SEV-2",
                        "reported_at": "10:15 AM",
                        "summary": "Users are experiencing intermittent login failures.",
                        "impact": "38% of login attempts are failing.",
                    },
                    "monitoring": {
                        "title": "Authentication Service Metrics",
                        "metrics": [
                            {"label": "Login failure rate", "value": "38%"},
                            {"label": "Average response time", "value": "2.8 seconds"},
                            {"label": "Service status", "value": "Degraded"},
                            {"label": "Database CPU", "value": "Not yet investigated"},
                        ],
                    },
                    "team_messages": [
                        {
                            "sender": "Sarah Chen",
                            "role": "Engineering Manager",
                            "time": "10:16 AM",
                            "message": "Please investigate before making production changes. Keep the team updated.",
                        },
                        {
                            "sender": "Alex Morgan",
                            "role": "Backend Engineer",
                            "time": "10:17 AM",
                            "message": "I'm seeing reports of intermittent login failures. I haven't identified the cause yet.",
                        },
                    ],
                },
                "options": [
                    {
                        "id": "database",
                        "label": "Investigate database connectivity",
                        "score": 10,
                        "feedback": "Monitoring reveals database connection timeouts and an exhausted connection pool.",
                        "skills": {"problem_solving": 4, "technical_diagnosis": 5, "risk_management": 5},
                        "state_updates": {"investigation_lead": "database_timeouts"},
                        "next_step": 2,
                    },
                    {
                        "id": "password",
                        "label": "Investigate password verification",
                        "score": 7,
                        "feedback": "Password verification is worth investigating, but database timeouts remain a stronger lead.",
                        "skills": {"problem_solving": 3, "technical_diagnosis": 3, "risk_management": 4},
                        "state_updates": {"investigation_lead": "password_verification"},
                        "next_step": 2,
                    },
                    {
                        "id": "deployment",
                        "label": "Review recent deployments",
                        "score": 8,
                        "feedback": "Reviewing recent deployments is a useful way to identify changes that may have contributed to the incident.",
                        "skills": {"problem_solving": 4, "technical_diagnosis": 4, "risk_management": 4},
                        "state_updates": {"investigation_lead": "recent_deployment"},
                        "next_step": 2,
                    },
                    {
                        "id": "rollback",
                        "label": "Immediately roll back the application",
                        "score": 2,
                        "feedback": "This is premature. You do not yet know whether a deployment caused the incident.",
                        "skills": {"problem_solving": 1, "technical_diagnosis": 1, "risk_management": 0},
                        "state_updates": {"investigation_lead": "unverified_rollback"},
                        "next_step": 2,
                    },
                ],
            },

            2: {
                "title": "Choose your next investigation",
                "message": (
                    "Sarah asks for your next step. You have gathered an initial "
                    "lead, but the root cause is not yet confirmed. Choose how "
                    "to investigate further."
                ),
                "evidence": {
                    "incident_report": {
                        "title": "Database Investigation Update",
                        "status": "Under Investigation",
                        "severity": "SEV-2",
                        "reported_at": "10:22 AM",
                        "summary": "Authentication requests are experiencing database connection timeouts.",
                        "impact": "The database connection pool is exhausted.",
                    },
                    "monitoring": {
                        "title": "Database Connection Metrics",
                        "metrics": [
                            {"label": "Active connections", "value": "95 / 100"},
                            {"label": "Idle connections", "value": "5"},
                            {"label": "Connection wait time", "value": "Elevated"},
                            {"label": "Database status", "value": "Under investigation"},
                        ],
                    },
                    "team_messages": [
                        {
                            "sender": "Alex Morgan",
                            "role": "Backend Engineer",
                            "time": "10:22 AM",
                            "message": "The connection pool appears nearly exhausted. I'm checking which requests are holding connections.",
                        },
                        {
                            "sender": "Sarah Chen",
                            "role": "Engineering Manager",
                            "time": "10:23 AM",
                            "message": "Let's identify the source before restarting or changing production services.",
                        },
                    ],
                },
                "options": [
                    {
                        "id": "pool_metrics",
                        "label": "Inspect connection pool usage and database metrics",
                        "score": 10,
                        "feedback": "You inspect active connections, pool limits, wait times, and database load. The application pool is exhausted while database CPU remains relatively low.",
                        "skills": {"problem_solving": 5, "technical_diagnosis": 5, "risk_management": 5},
                        "state_updates": {"finding": "pool_exhaustion", "database_cpu": "not_saturated"},
                        "next_step": 4,
                    },
                    {
                        "id": "database_logs",
                        "label": "Examine database logs and slow queries",
                        "score": 9,
                        "feedback": "The logs reveal long-running queries and connections that are not being released promptly. You have a strong lead involving connection lifecycle management.",
                        "skills": {"problem_solving": 4, "technical_diagnosis": 5, "risk_management": 4},
                        "state_updates": {"finding": "connection_lifecycle_issue", "slow_queries_found": True},
                        "next_step": 3,
                    },
                    {
                        "id": "restart_database",
                        "label": "Restart the production database",
                        "score": 1,
                        "feedback": "The restart temporarily clears connections, but interrupts active transactions and removes some useful diagnostic evidence. The incident is not yet resolved.",
                        "skills": {"problem_solving": 1, "technical_diagnosis": 0, "risk_management": 0},
                        "state_updates": {"finding": "temporary_recovery", "operational_risk": "elevated"},
                        "next_step": 5,
                    },
                ],
            },

            3: {
                "title": "Trace the connection lifecycle",
                "message": (
                    "The database logs point to long-running queries and connections "
                    "that are not being released promptly. Sarah asks you to recommend "
                    "the next engineering action."
                ),
                "evidence": {
                    "incident_report": {
                        "title": "Database Log Analysis",
                        "status": "Root Cause Investigation",
                        "severity": "SEV-2",
                        "reported_at": "10:28 AM",
                        "summary": "Database logs show repeated connection acquisition timeouts.",
                        "impact": "Authentication requests are queuing while waiting for database connections.",
                    },
                    "monitoring": {
                        "title": "Database Query Diagnostics",
                        "metrics": [
                            {"label": "Connection timeouts", "value": "Repeated"},
                            {"label": "Slow queries", "value": "Under review"},
                            {"label": "Connection pool", "value": "Exhausted"},
                            {"label": "Recent deployment", "value": "Not confirmed as cause"},
                        ],
                    },
                    "team_messages": [
                        {
                            "sender": "Alex Morgan",
                            "role": "Backend Engineer",
                            "time": "10:28 AM",
                            "message": "The logs confirm connection acquisition timeouts. We need to identify what is keeping connections occupied.",
                        },
                        {
                            "sender": "Sarah Chen",
                            "role": "Engineering Manager",
                            "time": "10:29 AM",
                            "message": "Good progress. Confirm the underlying cause before proposing a fix.",
                        },
                    ],
                },
                "options": [
                    {
                        "id": "inspect_connection_cleanup",
                        "label": "Trace connection acquisition, transaction handling, and cleanup",
                        "score": 10,
                        "feedback": "Excellent. You identify code paths that fail to release connections reliably. You recommend a tested fix and regression tests.",
                        "skills": {"problem_solving": 5, "technical_diagnosis": 5, "risk_management": 5},
                        "state_updates": {"recommended_action": "fix_connection_cleanup"},
                        "next_step": None,
                    },
                    {
                        "id": "increase_pool",
                        "label": "Increase the connection pool size immediately",
                        "score": 4,
                        "feedback": "Increasing the pool may temporarily reduce waiting, but it can hide a connection leak and overload the database. Measure capacity and fix connection handling first.",
                        "skills": {"problem_solving": 2, "technical_diagnosis": 2, "risk_management": 1},
                        "state_updates": {"recommended_action": "increase_pool_without_root_cause"},
                        "next_step": None,
                    },
                    {
                        "id": "ignore_slow_queries",
                        "label": "Ignore the slow queries and close the incident",
                        "score": 0,
                        "feedback": "The evidence has not been addressed. Closing the incident now risks another outage.",
                        "skills": {"problem_solving": 0, "technical_diagnosis": 0, "risk_management": 0},
                        "state_updates": {"recommended_action": "incident_closed_prematurely"},
                        "next_step": None,
                    },
                ],
            },

            4: {
                "title": "Diagnose pool exhaustion",
                "message": (
                    "Metrics show that the connection pool has reached its limit, "
                    "but database CPU is not saturated. Sarah asks what you should "
                    "investigate before changing capacity."
                ),
                "evidence": {
                    "incident_report": {
                        "title": "Connection Pool Diagnostic Report",
                        "status": "Investigation",
                        "severity": "SEV-2",
                        "reported_at": "10:35 AM",
                        "summary": "The application connection pool is exhausted despite relatively low database CPU usage.",
                        "impact": "Authentication requests are waiting for available database connections.",
                    },
                    "monitoring": {
                        "title": "Connection Pool Diagnostics",
                        "metrics": [
                            {"label": "Active connections", "value": "95 / 100"},
                            {"label": "Idle connections", "value": "5"},
                            {"label": "Database CPU", "value": "Low"},
                            {"label": "Connection wait time", "value": "Elevated"},
                        ],
                    },
                    "team_messages": [
                        {
                            "sender": "Alex Morgan",
                            "role": "Backend Engineer",
                            "time": "10:35 AM",
                            "message": "We need to identify whether requests are holding connections longer than expected.",
                        },
                        {
                            "sender": "Sarah Chen",
                            "role": "Engineering Manager",
                            "time": "10:36 AM",
                            "message": "Trace the connections before changing pool capacity. We need evidence of the underlying cause.",
                        },
                    ],
                },
                "options": [
                    {
                        "id": "trace_connection_leak",
                        "label": "Trace checked-out connections and identify connections not returned",
                        "score": 10,
                        "feedback": "Correct. Low database CPU combined with exhausted application connections suggests a connection leak or long-held connections. You recommend tracing ownership and cleanup.",
                        "skills": {"problem_solving": 5, "technical_diagnosis": 5, "risk_management": 5},
                        "state_updates": {"recommended_action": "trace_connection_leak"},
                        "next_step": None,
                    },
                    {
                        "id": "raise_pool_limit",
                        "label": "Raise the pool limit without further investigation",
                        "score": 3,
                        "feedback": "This may increase concurrency temporarily, but can shift the problem to the database and conceal the underlying issue.",
                        "skills": {"problem_solving": 2, "technical_diagnosis": 1, "risk_management": 1},
                        "state_updates": {"recommended_action": "raise_pool_limit_unverified"},
                        "next_step": None,
                    },
                    {
                        "id": "restart_service",
                        "label": "Restart the authentication service immediately",
                        "score": 2,
                        "feedback": "A restart may release connections temporarily, but without identifying the cause the issue may return. Coordinate and preserve diagnostic evidence.",
                        "skills": {"problem_solving": 1, "technical_diagnosis": 1, "risk_management": 1},
                        "state_updates": {"recommended_action": "restart_without_root_cause"},
                        "next_step": None,
                    },
                ],
            },

            5: {
                "title": "Manage the recovery",
                "message": (
                    "The database restart temporarily restored connectivity, but "
                    "active transactions were interrupted and the original cause "
                    "remains unknown. Sarah asks how you should proceed."
                ),
                "evidence": {
                    "incident_report": {
                        "title": "Service Recovery Report",
                        "status": "Recovery Verification",
                        "severity": "SEV-2",
                        "reported_at": "10:45 AM",
                        "summary": "The team is verifying database connection recovery and authentication service stability.",
                        "impact": "Login availability and response times must return to acceptable levels.",
                    },
                    "monitoring": {
                        "title": "Post-Recovery Health Check",
                        "metrics": [
                            {"label": "Connection pool", "value": "Recovering"},
                            {"label": "Login failure rate", "value": "Monitoring"},
                            {"label": "Response time", "value": "Monitoring"},
                            {"label": "Service status", "value": "Verification pending"},
                        ],
                    },
                    "team_messages": [
                        {
                            "sender": "Alex Morgan",
                            "role": "Backend Engineer",
                            "time": "10:45 AM",
                            "message": "The recovery action has been applied. I'm monitoring connection usage and authentication requests.",
                        },
                        {
                            "sender": "Sarah Chen",
                            "role": "Engineering Manager",
                            "time": "10:46 AM",
                            "message": "Please confirm service health, document the outcome, and share any follow-up actions.",
                        },
                    ],
                },
                "options": [
                    {
                        "id": "verify_and_investigate",
                        "label": "Verify service health, communicate the impact, and continue root-cause investigation",
                        "score": 10,
                        "feedback": "Good recovery management. You verify error rates and latency, communicate the temporary recovery, and continue investigating why connections accumulated.",
                        "skills": {"problem_solving": 5, "technical_diagnosis": 4, "risk_management": 5},
                        "state_updates": {"recommended_action": "verify_recovery_and_investigate"},
                        "next_step": None,
                    },
                    {
                        "id": "declare_resolved",
                        "label": "Declare the incident resolved because logins are working again",
                        "score": 2,
                        "feedback": "The service may be temporarily healthy, but the root cause remains. Declaring resolution too early risks recurrence.",
                        "skills": {"problem_solving": 1, "technical_diagnosis": 0, "risk_management": 0},
                        "state_updates": {"recommended_action": "premature_resolution"},
                        "next_step": None,
                    },
                    {
                        "id": "restart_again",
                        "label": "Restart the database again to be safe",
                        "score": 0,
                        "feedback": "Repeating a disruptive action without new evidence adds risk and does not address the underlying cause.",
                        "skills": {"problem_solving": 0, "technical_diagnosis": 0, "risk_management": 0},
                        "state_updates": {"recommended_action": "repeated_unnecessary_restart"},
                        "next_step": None,
                    },
                ],
            },
        },
    },

    "data-analyst-sales-decline": {
        "career_slug": "data-analyst",
        "career": "Data Analyst",
        "title": "The Declining Sales Mystery",
        "description": (
            "Investigate a 25% decline in monthly sales, identify the "
            "underlying business problem, and present recommendations."
        ),
        "steps": {
            1: {
                "title": "Investigate the sales decline",
                "message": (
                    "It is Monday morning at RetailPro. Your manager, "
                    "Emma, reports that monthly sales have dropped by 25%. "
                    "The leadership team wants to know what happened before "
                    "making major business decisions. You have access to "
                    "sales reports, transaction records, and regional data. "
                    "What do you investigate first?"
                ),
                "options": [
                    {
                        "id": "compare_sales",
                        "label": "Compare sales trends across products, regions, and previous months",
                        "score": 10,
                        "feedback": (
                            "Excellent approach. Comparing trends across "
                            "different dimensions helps identify where the "
                            "decline is concentrated instead of assuming "
                            "that the entire business is affected."
                        ),
                        "skills": {
                            "data_analysis": 5,
                            "critical_thinking": 5,
                            "communication": 2,
                        },
                        "state_updates": {
                            "investigation": "sales_trend_comparison",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "check_revenue_only",
                        "label": "Check the total revenue figure and report the decline",
                        "score": 5,
                        "feedback": (
                            "The revenue figure confirms the problem, but "
                            "does not explain it. You need to investigate "
                            "the underlying data to identify where and why "
                            "sales declined."
                        ),
                        "skills": {
                            "data_analysis": 2,
                            "critical_thinking": 2,
                            "communication": 2,
                        },
                        "state_updates": {
                            "investigation": "revenue_only",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "blame_marketing",
                        "label": "Assume the marketing team caused the decline",
                        "score": 1,
                        "feedback": (
                            "This conclusion is unsupported. You should "
                            "investigate the evidence before attributing "
                            "responsibility to a department."
                        ),
                        "skills": {
                            "data_analysis": 0,
                            "critical_thinking": 0,
                            "communication": 1,
                        },
                        "state_updates": {
                            "investigation": "unsupported_assumption",
                        },
                        "next_step": 2,
                    },
                ],
            },

            2: {
                "title": "Identify the root cause",
                "message": (
                    "Your initial analysis reveals that overall sales "
                    "declined mainly in the electronics category. Sales "
                    "transactions are down in three regions, while other "
                    "categories remain relatively stable. Emma asks you "
                    "how to investigate further before presenting a "
                    "conclusion."
                ),
                "options": [
                    {
                        "id": "segment_transactions",
                        "label": "Segment transaction data by product, region, price, and date",
                        "score": 10,
                        "feedback": (
                            "Strong analytical reasoning. Segmenting the "
                            "transactions helps isolate the affected "
                            "products and regions and reveals patterns "
                            "that aggregate revenue figures can hide."
                        ),
                        "skills": {
                            "data_analysis": 5,
                            "critical_thinking": 5,
                            "communication": 2,
                        },
                        "state_updates": {
                            "analysis_method": "transaction_segmentation",
                            "finding": "electronics_regional_decline",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "check_average_sales",
                        "label": "Calculate the average sales value across all categories",
                        "score": 5,
                        "feedback": (
                            "Average sales value provides useful context, "
                            "but combining all categories may hide the "
                            "specific products and regions responsible "
                            "for the decline."
                        ),
                        "skills": {
                            "data_analysis": 3,
                            "critical_thinking": 2,
                            "communication": 2,
                        },
                        "state_updates": {
                            "analysis_method": "overall_average",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "remove_outliers",
                        "label": "Remove unusual transactions immediately to make the data cleaner",
                        "score": 1,
                        "feedback": (
                            "Removing unusual transactions without "
                            "investigation can hide important business "
                            "events or data quality problems. Validate "
                            "outliers before excluding them."
                        ),
                        "skills": {
                            "data_analysis": 1,
                            "critical_thinking": 0,
                            "communication": 0,
                        },
                        "state_updates": {
                            "analysis_method": "unverified_outlier_removal",
                        },
                        "next_step": 3,
                    },
                ],
            },

            3: {
                "title": "Present your recommendations",
                "message": (
                    "Your analysis identifies that several electronics "
                    "products experienced stock shortages in the affected "
                    "regions. The available inventory records support this "
                    "finding, while marketing activity remained relatively "
                    "stable. Emma asks you to present your findings and "
                    "recommend the next business action."
                ),
                "options": [
                    {
                        "id": "evidence_based_report",
                        "label": "Present the evidence, explain the inventory problem, and recommend improving stock planning",
                        "score": 10,
                        "feedback": (
                            "Excellent work. You connect the sales decline "
                            "to inventory shortages, support your conclusion "
                            "with evidence, and provide an actionable "
                            "recommendation for management."
                        ),
                        "skills": {
                            "data_analysis": 5,
                            "critical_thinking": 5,
                            "communication": 5,
                        },
                        "state_updates": {
                            "final_finding": "inventory_shortages",
                            "recommendation": "improve_stock_planning",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "request_more_data",
                        "label": "Explain your findings but request additional inventory data before making a recommendation",
                        "score": 7,
                        "feedback": (
                            "A cautious and reasonable decision. Additional "
                            "data can strengthen your recommendation, "
                            "although the existing evidence already supports "
                            "a preliminary inventory-related action."
                        ),
                        "skills": {
                            "data_analysis": 3,
                            "critical_thinking": 4,
                            "communication": 3,
                        },
                        "state_updates": {
                            "final_finding": "inventory_issue_under_review",
                            "recommendation": "request_more_inventory_data",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "recommend_discount",
                        "label": "Recommend immediate discounts across all product categories",
                        "score": 1,
                        "feedback": (
                            "This recommendation does not address the "
                            "identified inventory shortages. Broad discounts "
                            "could reduce profit without restoring product "
                            "availability."
                        ),
                        "skills": {
                            "data_analysis": 0,
                            "critical_thinking": 0,
                            "communication": 1,
                        },
                        "state_updates": {
                            "final_finding": "unsupported_discount_strategy",
                            "recommendation": "broad_discounts",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },


    "data-scientist-customer-churn": {
        "career_slug": "data-scientist",
        "career": "Data Scientist",
        "title": "The Customer Churn Prediction Challenge",
        "description": (
            "Analyze customer behavior, develop a predictive model to "
            "identify customers at risk of leaving, and recommend "
            "data-driven retention strategies."
        ),
        "steps": {
            1: {
                "title": "Explore customer behavior",
                "message": (
                    "You have joined DataWise as a junior Data Scientist. "
                    "The company has noticed an increase in customers "
                    "canceling their subscriptions. Your manager, Sarah, "
                    "provides customer records containing subscription "
                    "history, usage patterns, support interactions, and "
                    "payment information. What do you investigate first?"
                ),
                "options": [
                    {
                        "id": "explore_customer_patterns",
                        "label": "Explore customer behavior, usage patterns, and cancellation trends",
                        "score": 10,
                        "feedback": (
                            "Excellent approach. Exploratory data analysis "
                            "helps reveal patterns, relationships, and "
                            "potential factors associated with customer churn."
                        ),
                        "skills": {
                            "statistical_analysis": 5,
                            "machine_learning": 3,
                            "critical_thinking": 4,
                        },
                        "state_updates": {
                            "investigation": "customer_behavior_analysis",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "check_churn_percentage",
                        "label": "Calculate the overall customer cancellation percentage",
                        "score": 5,
                        "feedback": (
                            "This establishes the scale of the problem, "
                            "but further analysis is needed to understand "
                            "which customers are leaving and why."
                        ),
                        "skills": {
                            "statistical_analysis": 3,
                            "machine_learning": 1,
                            "critical_thinking": 2,
                        },
                        "state_updates": {
                            "investigation": "overall_churn_rate",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "build_model_immediately",
                        "label": "Train a prediction model immediately without exploring the data",
                        "score": 1,
                        "feedback": (
                            "Building a model without understanding the "
                            "dataset can produce unreliable predictions. "
                            "First investigate data quality, patterns, "
                            "and relevant variables."
                        ),
                        "skills": {
                            "statistical_analysis": 0,
                            "machine_learning": 1,
                            "critical_thinking": 0,
                        },
                        "state_updates": {
                            "investigation": "premature_modeling",
                        },
                        "next_step": 2,
                    },
                ],
            },

            2: {
                "title": "Select a predictive modeling approach",
                "message": (
                    "Your exploration reveals that customers with declining "
                    "product usage, frequent support complaints, and "
                    "short subscription histories are more likely to cancel. "
                    "Sarah asks you to develop a model that predicts which "
                    "active customers are at risk of leaving."
                ),
                "options": [
                    {
                        "id": "build_classification_model",
                        "label": "Build a classification model using historical labeled customer data",
                        "score": 10,
                        "feedback": (
                            "Excellent decision. Churn prediction is a "
                            "classification problem. Historical labeled "
                            "records can help a supervised learning model "
                            "identify customers at risk."
                        ),
                        "skills": {
                            "statistical_analysis": 3,
                            "machine_learning": 5,
                            "critical_thinking": 5,
                        },
                        "state_updates": {
                            "modeling_approach": "supervised_classification",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "use_clustering_only",
                        "label": "Use customer clustering to group customers by behavior",
                        "score": 6,
                        "feedback": (
                            "Clustering can reveal useful customer segments, "
                            "but it does not directly predict whether an "
                            "individual customer will cancel. Consider a "
                            "supervised classification approach."
                        ),
                        "skills": {
                            "statistical_analysis": 4,
                            "machine_learning": 3,
                            "critical_thinking": 3,
                        },
                        "state_updates": {
                            "modeling_approach": "customer_clustering",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "predict_manually",
                        "label": "Flag customers based only on one usage metric",
                        "score": 1,
                        "feedback": (
                            "A single metric may overlook important "
                            "relationships between customer behavior, "
                            "support history, and subscription activity."
                        ),
                        "skills": {
                            "statistical_analysis": 1,
                            "machine_learning": 0,
                            "critical_thinking": 1,
                        },
                        "state_updates": {
                            "modeling_approach": "single_metric_rule",
                        },
                        "next_step": 3,
                    },
                ],
            },

            3: {
                "title": "Evaluate the model and recommend action",
                "message": (
                    "Your classification model has been trained. It "
                    "identifies customers at risk of cancellation, but "
                    "Sarah reminds you that accuracy alone may be "
                    "misleading, especially when churn cases are less "
                    "common than retained customers. How do you present "
                    "your results?"
                ),
                "options": [
                    {
                        "id": "evaluate_multiple_metrics",
                        "label": "Evaluate precision, recall, F1-score, and the confusion matrix, then recommend targeted retention actions",
                        "score": 10,
                        "feedback": (
                            "Outstanding work. Evaluating multiple metrics "
                            "provides a more complete picture of model "
                            "performance. Targeted retention strategies "
                            "turn predictions into practical business value."
                        ),
                        "skills": {
                            "statistical_analysis": 5,
                            "machine_learning": 5,
                            "critical_thinking": 5,
                        },
                        "state_updates": {
                            "model_evaluation": "comprehensive_evaluation",
                            "recommendation": "targeted_retention",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "report_accuracy_only",
                        "label": "Report the model's accuracy score and recommend deploying it",
                        "score": 4,
                        "feedback": (
                            "Accuracy is useful but can hide poor detection "
                            "of customers who actually churn. Evaluate "
                            "precision, recall, and other relevant metrics "
                            "before recommending deployment."
                        ),
                        "skills": {
                            "statistical_analysis": 2,
                            "machine_learning": 2,
                            "critical_thinking": 2,
                        },
                        "state_updates": {
                            "model_evaluation": "accuracy_only",
                            "recommendation": "immediate_deployment",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "deploy_without_validation",
                        "label": "Deploy the model immediately without checking its predictions",
                        "score": 1,
                        "feedback": (
                            "Deploying an unvalidated model can lead to "
                            "unreliable decisions. Model performance and "
                            "potential errors should be evaluated first."
                        ),
                        "skills": {
                            "statistical_analysis": 0,
                            "machine_learning": 1,
                            "critical_thinking": 0,
                        },
                        "state_updates": {
                            "model_evaluation": "unvalidated",
                            "recommendation": "premature_deployment",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },


    "architect-building-design": {
        "career_slug": "architect",
        "career": "Architect",
        "title": "The Sustainable Community Center Challenge",
        "description": (
            "Design a sustainable community center that meets client "
            "requirements, balances functionality and aesthetics, and "
            "complies with safety and environmental considerations."
        ),
        "steps": {
            1: {
                "title": "Understand the project requirements",
                "message": (
                    "You have joined UrbanForm Studio as a junior Architect. "
                    "Your team has been asked to design a community center "
                    "for a growing neighborhood. The client needs spaces for "
                    "community events, workshops, and recreational activities. "
                    "The site has a limited budget and specific accessibility "
                    "requirements. What do you do first?"
                ),
                "options": [
                    {
                        "id": "analyze_client_and_site",
                        "label": "Review the client brief, site conditions, budget, and accessibility requirements",
                        "score": 10,
                        "feedback": (
                            "Excellent approach. Understanding the brief and "
                            "site constraints establishes a strong foundation "
                            "for a functional and feasible architectural design."
                        ),
                        "skills": {
                            "design_planning": 5,
                            "spatial_design": 3,
                            "problem_solving": 4,
                        },
                        "state_updates": {
                            "project_analysis": "comprehensive_site_analysis",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "sketch_immediately",
                        "label": "Start sketching an attractive building without reviewing the requirements",
                        "score": 4,
                        "feedback": (
                            "Sketching can help explore ideas, but ignoring "
                            "the brief and site constraints may lead to "
                            "unworkable design decisions."
                        ),
                        "skills": {
                            "design_planning": 2,
                            "spatial_design": 3,
                            "problem_solving": 1,
                        },
                        "state_updates": {
                            "project_analysis": "premature_concept_design",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "focus_on_appearance",
                        "label": "Prioritize the exterior appearance before considering the building's purpose",
                        "score": 1,
                        "feedback": (
                            "Aesthetics matter, but architecture must also "
                            "address functionality, safety, accessibility, "
                            "and the needs of the people using the building."
                        ),
                        "skills": {
                            "design_planning": 0,
                            "spatial_design": 1,
                            "problem_solving": 1,
                        },
                        "state_updates": {
                            "project_analysis": "appearance_first",
                        },
                        "next_step": 2,
                    },
                ],
            },
            2: {
                "title": "Develop the architectural concept",
                "message": (
                    "Your site analysis is complete. The community center "
                    "needs a multipurpose hall, workshop rooms, accessible "
                    "facilities, and outdoor gathering areas. The client also "
                    "wants natural lighting and reduced energy consumption. "
                    "How do you develop the initial design?"
                ),
                "options": [
                    {
                        "id": "create_integrated_design",
                        "label": "Develop a functional spatial layout that integrates natural lighting, accessibility, and sustainable materials",
                        "score": 10,
                        "feedback": (
                            "Excellent design thinking. Integrating spatial "
                            "planning, accessibility, and sustainability "
                            "creates a cohesive architectural concept."
                        ),
                        "skills": {
                            "design_planning": 4,
                            "spatial_design": 5,
                            "problem_solving": 4,
                        },
                        "state_updates": {
                            "design_concept": "integrated_sustainable_design",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "maximize_floor_area",
                        "label": "Maximize the number of rooms without considering circulation and natural lighting",
                        "score": 5,
                        "feedback": (
                            "Space efficiency is important, but circulation, "
                            "comfort, accessibility, and daylight should "
                            "also influence the layout."
                        ),
                        "skills": {
                            "design_planning": 3,
                            "spatial_design": 2,
                            "problem_solving": 2,
                        },
                        "state_updates": {
                            "design_concept": "space_maximization",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "copy_existing_design",
                        "label": "Copy a previous community center design without adapting it to the site",
                        "score": 1,
                        "feedback": (
                            "Existing designs can provide inspiration, but "
                            "each project requires a solution adapted to "
                            "its own context, users, and constraints."
                        ),
                        "skills": {
                            "design_planning": 1,
                            "spatial_design": 1,
                            "problem_solving": 0,
                        },
                        "state_updates": {
                            "design_concept": "unadapted_existing_design",
                        },
                        "next_step": 3,
                    },
                ],
            },
            3: {
                "title": "Present and refine the design",
                "message": (
                    "You present your initial concept to the client. They "
                    "like the overall layout but raise concerns about "
                    "construction costs and ask whether the design can "
                    "be more energy-efficient. How do you respond?"
                ),
                "options": [
                    {
                        "id": "refine_with_client_feedback",
                        "label": "Review material alternatives, improve passive energy strategies, and present revised plans with cost considerations",
                        "score": 10,
                        "feedback": (
                            "Outstanding work. Responding constructively to "
                            "feedback while balancing cost, sustainability, "
                            "and design quality is essential to architectural "
                            "practice."
                        ),
                        "skills": {
                            "design_planning": 5,
                            "spatial_design": 4,
                            "problem_solving": 5,
                        },
                        "state_updates": {
                            "design_revision": "sustainable_cost_optimized",
                            "client_communication": "collaborative",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "reduce_material_quality",
                        "label": "Reduce material quality across the project to lower construction costs",
                        "score": 4,
                        "feedback": (
                            "Cost control matters, but reducing material "
                            "quality without evaluating durability, safety, "
                            "and lifecycle costs can create future problems."
                        ),
                        "skills": {
                            "design_planning": 2,
                            "spatial_design": 2,
                            "problem_solving": 2,
                        },
                        "state_updates": {
                            "design_revision": "unbalanced_cost_reduction",
                            "client_communication": "limited",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "reject_client_feedback",
                        "label": "Reject the client's suggestions and keep the original design unchanged",
                        "score": 1,
                        "feedback": (
                            "Architectural projects require collaboration. "
                            "Client feedback should be evaluated carefully "
                            "against project goals and professional standards."
                        ),
                        "skills": {
                            "design_planning": 1,
                            "spatial_design": 0,
                            "problem_solving": 0,
                        },
                        "state_updates": {
                            "design_revision": "no_revision",
                            "client_communication": "unresponsive",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },


    "medical-doctor-patient-assessment": {
        "career_slug": "medical-doctor",
        "career": "Medical Doctor",
        "title": "The Emergency Department Challenge",
        "description": (
            "Assess a patient presenting with concerning symptoms, "
            "identify potential clinical risks, and develop a safe "
            "evidence-based care plan."
        ),
        "steps": {
            1: {
                "title": "Assess the patient's condition",
                "message": (
                    "You are a junior doctor working under the supervision "
                    "of a senior physician in a hospital emergency department. "
                    "A 52-year-old patient arrives reporting chest discomfort, "
                    "shortness of breath, and sweating. What is your first action?"
                ),
                "options": [
                    {
                        "id": "assess_stability_and_escalate",
                        "label": "Assess airway, breathing, circulation, vital signs, and immediately alert the senior emergency team",
                        "score": 10,
                        "feedback": (
                            "Excellent clinical prioritization. Rapid assessment "
                            "of vital signs and immediate escalation help identify "
                            "life-threatening conditions without delaying care."
                        ),
                        "skills": {
                            "clinical_reasoning": 5,
                            "patient_assessment": 5,
                            "patient_safety": 4,
                        },
                        "state_updates": {
                            "initial_assessment": "urgent_stability_assessment",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "take_detailed_history_first",
                        "label": "Begin a detailed medical history before checking the patient's vital signs",
                        "score": 4,
                        "feedback": (
                            "Medical history is important, but potentially unstable "
                            "patients require immediate assessment of vital signs "
                            "and urgent clinical risks first."
                        ),
                        "skills": {
                            "clinical_reasoning": 2,
                            "patient_assessment": 3,
                            "patient_safety": 1,
                        },
                        "state_updates": {
                            "initial_assessment": "history_before_stabilization",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "assume_anxiety",
                        "label": "Assume the symptoms are caused by anxiety and reassure the patient without further assessment",
                        "score": 1,
                        "feedback": (
                            "These symptoms may indicate a serious medical "
                            "condition. Making assumptions without assessment "
                            "could delay urgent treatment."
                        ),
                        "skills": {
                            "clinical_reasoning": 0,
                            "patient_assessment": 1,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "initial_assessment": "premature_diagnosis",
                        },
                        "next_step": 2,
                    },
                ],
            },
            2: {
                "title": "Investigate the possible causes",
                "message": (
                    "The patient is receiving urgent monitoring and the senior "
                    "team has been informed. Initial observations show an elevated "
                    "heart rate and blood pressure. The symptoms remain concerning "
                    "for a possible cardiac emergency. Which investigation "
                    "should you prioritize under the senior physician's direction?"
                ),
                "options": [
                    {
                        "id": "prioritize_ecg_and_urgent_workup",
                        "label": "Arrange an immediate 12-lead ECG and appropriate urgent investigations according to the emergency protocol",
                        "score": 10,
                        "feedback": (
                            "Excellent decision. A prompt ECG is a key early "
                            "investigation for suspected acute coronary syndrome. "
                            "Further investigations should be guided by the "
                            "clinical team and local protocol."
                        ),
                        "skills": {
                            "clinical_reasoning": 5,
                            "patient_assessment": 4,
                            "patient_safety": 5,
                        },
                        "state_updates": {
                            "investigation": "urgent_ecg_and_protocol_workup",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "order_routine_tests",
                        "label": "Request routine blood tests but postpone the ECG until the next available appointment",
                        "score": 4,
                        "feedback": (
                            "Blood tests can provide useful information, but "
                            "delaying an ECG in a patient with possible cardiac "
                            "emergency symptoms is unsafe."
                        ),
                        "skills": {
                            "clinical_reasoning": 2,
                            "patient_assessment": 2,
                            "patient_safety": 1,
                        },
                        "state_updates": {
                            "investigation": "delayed_ecg",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "diagnose_from_symptoms",
                        "label": "Make a definitive diagnosis based only on the symptoms without further investigation",
                        "score": 1,
                        "feedback": (
                            "Symptoms help guide clinical suspicion, but a "
                            "definitive diagnosis requires appropriate examination "
                            "and investigations."
                        ),
                        "skills": {
                            "clinical_reasoning": 1,
                            "patient_assessment": 0,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "investigation": "unsupported_diagnosis",
                        },
                        "next_step": 3,
                    },
                ],
            },
            3: {
                "title": "Coordinate safe patient care",
                "message": (
                    "The ECG and further investigations have been completed "
                    "by the emergency team. The findings are concerning for "
                    "an acute cardiac condition. The senior physician asks "
                    "you to help coordinate the next steps. What is the "
                    "most appropriate response?"
                ),
                "options": [
                    {
                        "id": "coordinate_supervised_care",
                        "label": "Communicate the findings promptly, continue monitoring, and coordinate the senior physician's evidence-based treatment plan",
                        "score": 10,
                        "feedback": (
                            "Outstanding clinical judgment. Clear communication, "
                            "ongoing monitoring, and supervised evidence-based "
                            "care help protect the patient and support timely "
                            "clinical decisions."
                        ),
                        "skills": {
                            "clinical_reasoning": 5,
                            "patient_assessment": 4,
                            "patient_safety": 5,
                        },
                        "state_updates": {
                            "care_coordination": "supervised_evidence_based_care",
                            "clinical_communication": "timely_escalation",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "manage_without_consultation",
                        "label": "Choose a treatment plan independently without consulting the senior physician",
                        "score": 2,
                        "feedback": (
                            "Junior doctors should work within their competence "
                            "and local protocols. Significant emergency treatment "
                            "decisions require appropriate senior supervision."
                        ),
                        "skills": {
                            "clinical_reasoning": 2,
                            "patient_assessment": 1,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "care_coordination": "independent_unapproved_decision",
                            "clinical_communication": "insufficient_escalation",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "delay_communication",
                        "label": "Wait until all possible results are available before informing the senior physician",
                        "score": 1,
                        "feedback": (
                            "Potentially urgent findings should be communicated "
                            "promptly. Delayed escalation can put patient safety "
                            "at risk."
                        ),
                        "skills": {
                            "clinical_reasoning": 0,
                            "patient_assessment": 1,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "care_coordination": "delayed_escalation",
                            "clinical_communication": "delayed",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },


    "nurse-patient-monitoring": {
        "career_slug": "nurse",
        "career": "Nurse",
        "title": "The Patient Care Challenge",
        "description": (
            "Monitor a patient's condition, recognize changes in their "
            "health status, communicate concerns, and support safe "
            "patient-centered care."
        ),
        "steps": {
            1: {
                "title": "Recognize changes in patient condition",
                "message": (
                    "You are a registered nurse working on a hospital ward. "
                    "A patient recovering from surgery tells you they suddenly "
                    "feel dizzy and unusually short of breath. You notice that "
                    "they appear pale and uncomfortable. What should you do first?"
                ),
                "options": [
                    {
                        "id": "assess_and_escalate",
                        "label": "Immediately assess the patient's condition, obtain relevant observations, and escalate concerns according to hospital protocol",
                        "score": 10,
                        "feedback": (
                            "Excellent prioritization. Recognizing concerning "
                            "changes, carrying out an appropriate assessment, "
                            "and escalating promptly support patient safety."
                        ),
                        "skills": {
                            "patient_monitoring": 5,
                            "clinical_observation": 5,
                            "patient_safety": 4,
                        },
                        "state_updates": {
                            "patient_condition": "prompt_assessment_and_escalation",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "document_and_recheck_later",
                        "label": "Document the patient's complaint and plan to check again during the next routine observation round",
                        "score": 3,
                        "feedback": (
                            "Documentation is important, but sudden changes "
                            "in a patient's condition require timely assessment "
                            "and appropriate escalation rather than routine follow-up."
                        ),
                        "skills": {
                            "patient_monitoring": 2,
                            "clinical_observation": 2,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "patient_condition": "delayed_assessment",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "dismiss_as_recovery",
                        "label": "Assume the symptoms are a normal part of recovery and reassure the patient without further assessment",
                        "score": 1,
                        "feedback": (
                            "New dizziness and shortness of breath should not "
                            "be dismissed. Changes in patient condition require "
                            "appropriate assessment and clinical attention."
                        ),
                        "skills": {
                            "patient_monitoring": 0,
                            "clinical_observation": 1,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "patient_condition": "symptoms_dismissed",
                        },
                        "next_step": 2,
                    },
                ],
            },
            2: {
                "title": "Communicate clinical observations",
                "message": (
                    "You have completed an initial assessment and obtained "
                    "the patient's observations. The findings are concerning "
                    "and require prompt clinical review. How should you "
                    "communicate your concerns?"
                ),
                "options": [
                    {
                        "id": "structured_escalation",
                        "label": "Promptly contact the appropriate clinical team and communicate the situation using a structured handover such as SBAR",
                        "score": 10,
                        "feedback": (
                            "Excellent communication. A structured handover "
                            "helps the clinical team understand the situation, "
                            "relevant background, assessment findings, and "
                            "the urgency of the concern."
                        ),
                        "skills": {
                            "patient_monitoring": 3,
                            "clinical_observation": 4,
                            "patient_safety": 5,
                        },
                        "state_updates": {
                            "communication": "structured_prompt_escalation",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "inform_colleague_later",
                        "label": "Mention the observations informally to a colleague and wait for the next routine team discussion",
                        "score": 3,
                        "feedback": (
                            "Team communication matters, but concerning "
                            "observations require timely escalation through "
                            "the appropriate clinical communication channels."
                        ),
                        "skills": {
                            "patient_monitoring": 2,
                            "clinical_observation": 2,
                            "patient_safety": 1,
                        },
                        "state_updates": {
                            "communication": "informal_delayed_handover",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "wait_for_confirmation",
                        "label": "Wait until another nurse independently notices the same changes before reporting them",
                        "score": 1,
                        "feedback": (
                            "You should not delay reporting a concerning "
                            "change while waiting for someone else to notice it. "
                            "Timely escalation is an important nursing responsibility."
                        ),
                        "skills": {
                            "patient_monitoring": 1,
                            "clinical_observation": 0,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "communication": "escalation_not_initiated",
                        },
                        "next_step": 3,
                    },
                ],
            },
            3: {
                "title": "Maintain safe patient-centered care",
                "message": (
                    "The clinical team has been informed and is reviewing "
                    "the patient. You are responsible for continuing nursing "
                    "care while following the team's instructions. What "
                    "should you prioritize?"
                ),
                "options": [
                    {
                        "id": "monitor_document_and_support",
                        "label": "Continue appropriate monitoring, document observations accurately, communicate changes, and provide reassurance while following the care plan",
                        "score": 10,
                        "feedback": (
                            "Outstanding nursing judgment. Ongoing monitoring, "
                            "accurate documentation, clear communication, and "
                            "compassionate patient support contribute to safe "
                            "and coordinated care."
                        ),
                        "skills": {
                            "patient_monitoring": 5,
                            "clinical_observation": 4,
                            "patient_safety": 5,
                        },
                        "state_updates": {
                            "ongoing_care": "monitored_documented_patient_centered_care",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "focus_only_on_documentation",
                        "label": "Complete the documentation first and postpone further patient observation",
                        "score": 3,
                        "feedback": (
                            "Accurate documentation is essential, but it should "
                            "not replace ongoing patient observation when there "
                            "are concerns about the patient's condition."
                        ),
                        "skills": {
                            "patient_monitoring": 2,
                            "clinical_observation": 2,
                            "patient_safety": 1,
                        },
                        "state_updates": {
                            "ongoing_care": "documentation_without_ongoing_monitoring",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "leave_patient_unattended",
                        "label": "Leave the patient without arranging appropriate monitoring or handover because the clinical team has been notified",
                        "score": 1,
                        "feedback": (
                            "Informing the clinical team does not remove the "
                            "need for appropriate nursing monitoring and "
                            "continuity of care."
                        ),
                        "skills": {
                            "patient_monitoring": 0,
                            "clinical_observation": 1,
                            "patient_safety": 0,
                        },
                        "state_updates": {
                            "ongoing_care": "monitoring_and_handover_neglected",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },


    "graphic-designer-brand-identity": {
        "career_slug": "graphic-designer",
        "career": "Graphic Designer",
        "title": "The Brand Identity Redesign Challenge",
        "description": (
            "Develop a visual brand identity that communicates a client's "
            "values, appeals to its target audience, and meets business goals."
        ),
        "steps": {
            1: {
                "title": "Understand the brand and audience",
                "message": (
                    "You have joined CreativeStudio as a junior Graphic Designer. "
                    "A startup called GreenNest wants to refresh its brand identity. "
                    "The client sells sustainable home products and wants to appeal "
                    "to environmentally conscious young professionals. Before "
                    "creating designs, what should you do first?"
                ),
                "options": [
                    {
                        "id": "research_brand_audience",
                        "label": "Research the client's values, target audience, competitors, and brand positioning",
                        "score": 10,
                        "feedback": (
                            "Excellent decision. Understanding the brand and its "
                            "audience creates a strong foundation for meaningful "
                            "visual design decisions."
                        ),
                        "skills": {
                            "visual_design": 3,
                            "creative_thinking": 5,
                            "communication": 4,
                        },
                        "state_updates": {
                            "research": "brand_and_audience_research",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "collect_visual_preferences",
                        "label": "Ask the client which colors and fonts they personally prefer",
                        "score": 5,
                        "feedback": (
                            "Client preferences are useful, but design decisions "
                            "should also reflect audience expectations, brand "
                            "values, and market positioning."
                        ),
                        "skills": {
                            "visual_design": 3,
                            "creative_thinking": 2,
                            "communication": 3,
                        },
                        "state_updates": {
                            "research": "client_visual_preferences",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "start_logo_immediately",
                        "label": "Start drawing a logo immediately without researching the brand",
                        "score": 1,
                        "feedback": (
                            "Starting without understanding the brief can produce "
                            "designs that look attractive but fail to communicate "
                            "the brand's identity or appeal to its audience."
                        ),
                        "skills": {
                            "visual_design": 1,
                            "creative_thinking": 0,
                            "communication": 0,
                        },
                        "state_updates": {
                            "research": "premature_design",
                        },
                        "next_step": 2,
                    },
                ],
            },

            2: {
                "title": "Develop the visual identity",
                "message": (
                    "Your research shows that GreenNest values sustainability, "
                    "simplicity, and trust. Its audience prefers clean, modern "
                    "designs with natural visual elements. The client asks you "
                    "to propose a visual direction for the new brand identity."
                ),
                "options": [
                    {
                        "id": "create_cohesive_identity",
                        "label": "Develop a cohesive concept with a logo, natural color palette, typography, and reusable visual elements",
                        "score": 10,
                        "feedback": (
                            "Excellent design thinking. A consistent visual "
                            "system creates a recognizable identity and ensures "
                            "that every brand element communicates the same message."
                        ),
                        "skills": {
                            "visual_design": 5,
                            "creative_thinking": 5,
                            "communication": 3,
                        },
                        "state_updates": {
                            "design_direction": "cohesive_visual_identity",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "design_logo_only",
                        "label": "Focus on creating an attractive logo without considering other brand elements",
                        "score": 5,
                        "feedback": (
                            "A strong logo is important, but a complete brand "
                            "identity also needs consistent colors, typography, "
                            "and supporting visual elements."
                        ),
                        "skills": {
                            "visual_design": 3,
                            "creative_thinking": 3,
                            "communication": 1,
                        },
                        "state_updates": {
                            "design_direction": "logo_focused",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "copy_competitor",
                        "label": "Copy the visual style of a successful competitor",
                        "score": 1,
                        "feedback": (
                            "Copying another brand risks weakening originality "
                            "and confusing customers. Use competitor research "
                            "for inspiration, not imitation."
                        ),
                        "skills": {
                            "visual_design": 1,
                            "creative_thinking": 0,
                            "communication": 0,
                        },
                        "state_updates": {
                            "design_direction": "competitor_imitation",
                        },
                        "next_step": 3,
                    },
                ],
            },

            3: {
                "title": "Present and refine the design",
                "message": (
                    "You present your initial brand identity to GreenNest. "
                    "The client likes the concept but says the logo needs "
                    "better readability at small sizes and the color palette "
                    "should remain accessible across digital platforms. "
                    "How do you respond?"
                ),
                "options": [
                    {
                        "id": "refine_and_validate",
                        "label": "Refine logo scalability, check color contrast, gather feedback, and present the updated identity",
                        "score": 10,
                        "feedback": (
                            "Outstanding work. You combine visual quality, "
                            "accessibility, practical application, and client "
                            "feedback to deliver a stronger brand identity."
                        ),
                        "skills": {
                            "visual_design": 5,
                            "creative_thinking": 4,
                            "communication": 5,
                        },
                        "state_updates": {
                            "final_design": "accessible_refined_identity",
                            "client_outcome": "approved",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "make_requested_changes",
                        "label": "Adjust the logo based on the client's feedback without testing its accessibility",
                        "score": 6,
                        "feedback": (
                            "Responding to feedback is important, but checking "
                            "readability and accessibility helps ensure the "
                            "final design works for a wider audience."
                        ),
                        "skills": {
                            "visual_design": 3,
                            "creative_thinking": 2,
                            "communication": 4,
                        },
                        "state_updates": {
                            "final_design": "revised_identity",
                            "client_outcome": "revision_pending",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "reject_feedback",
                        "label": "Keep the original design and tell the client that no changes are necessary",
                        "score": 1,
                        "feedback": (
                            "Ignoring constructive feedback can prevent the "
                            "design from meeting client needs. Professional "
                            "design involves collaboration and refinement."
                        ),
                        "skills": {
                            "visual_design": 1,
                            "creative_thinking": 0,
                            "communication": 0,
                        },
                        "state_updates": {
                            "final_design": "unchanged_identity",
                            "client_outcome": "not_approved",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },



    "ai-ml-model-accuracy": {
        "career_slug": "ai-ml-engineer",
        "career": "AI / Machine Learning Engineer",
        "title": "The Inaccurate AI Model",
        "description": (
            "Investigate an AI model producing unreliable predictions, "
            "identify the underlying problem, and recommend improvements."
        ),
        "steps": {
            1: {
                "title": "Investigate model performance",
                "message": (
                    "Your company, PredictAI, has deployed a machine-learning "
                    "model to predict customer churn. The support team reports "
                    "that many predictions are incorrect. Your manager, Alex, "
                    "asks you to investigate before the model affects more "
                    "business decisions. What do you examine first?"
                ),
                "options": [
                    {
                        "id": "evaluate_metrics",
                        "label": "Evaluate model performance using a validation dataset and multiple metrics",
                        "score": 10,
                        "feedback": (
                            "Excellent. Evaluating precision, recall, F1-score, "
                            "and the confusion matrix helps reveal the types "
                            "of prediction errors."
                        ),
                        "skills": {
                            "machine_learning": 5,
                            "problem_solving": 5,
                            "critical_thinking": 3,
                        },
                        "state_updates": {
                            "investigation": "model_evaluation",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "check_accuracy",
                        "label": "Check the overall accuracy score only",
                        "score": 5,
                        "feedback": (
                            "Accuracy provides a useful starting point, but "
                            "it can hide poor performance on important classes, "
                            "especially when the dataset is imbalanced."
                        ),
                        "skills": {
                            "machine_learning": 3,
                            "problem_solving": 2,
                            "critical_thinking": 2,
                        },
                        "state_updates": {
                            "investigation": "accuracy_only",
                        },
                        "next_step": 2,
                    },
                    {
                        "id": "retrain_immediately",
                        "label": "Immediately retrain the model with the same dataset",
                        "score": 1,
                        "feedback": (
                            "Retraining without understanding the errors may "
                            "produce the same problems. Investigate the model "
                            "and its data first."
                        ),
                        "skills": {
                            "machine_learning": 1,
                            "problem_solving": 0,
                            "critical_thinking": 0,
                        },
                        "state_updates": {
                            "investigation": "unverified_retraining",
                        },
                        "next_step": 2,
                    },
                ],
            },

            2: {
                "title": "Identify the root cause",
                "message": (
                    "Your evaluation reveals that the model performs well "
                    "on most customers but frequently misses customers who "
                    "actually leave the service. You discover that the "
                    "training dataset contains far fewer examples of "
                    "customers who churn. Alex asks how you should address "
                    "this problem."
                ),
                "options": [
                    {
                        "id": "handle_imbalance",
                        "label": "Investigate class imbalance and evaluate appropriate resampling or class weighting",
                        "score": 10,
                        "feedback": (
                            "Correct. The model may be biased toward the "
                            "majority class. Carefully evaluating class "
                            "weighting or resampling can improve minority-class "
                            "performance."
                        ),
                        "skills": {
                            "machine_learning": 5,
                            "problem_solving": 5,
                            "critical_thinking": 5,
                        },
                        "state_updates": {
                            "root_cause": "class_imbalance",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "add_features",
                        "label": "Add more customer features without checking their quality",
                        "score": 4,
                        "feedback": (
                            "Additional features might help, but introducing "
                            "unverified data can add noise or data leakage. "
                            "Investigate the existing dataset first."
                        ),
                        "skills": {
                            "machine_learning": 2,
                            "problem_solving": 2,
                            "critical_thinking": 1,
                        },
                        "state_updates": {
                            "root_cause": "unverified_features",
                        },
                        "next_step": 3,
                    },
                    {
                        "id": "increase_epochs",
                        "label": "Increase training epochs to improve the model",
                        "score": 2,
                        "feedback": (
                            "More training epochs do not solve class imbalance "
                            "and may cause overfitting. The underlying data "
                            "problem needs attention."
                        ),
                        "skills": {
                            "machine_learning": 1,
                            "problem_solving": 1,
                            "critical_thinking": 0,
                        },
                        "state_updates": {
                            "root_cause": "unverified_training_changes",
                        },
                        "next_step": 3,
                    },
                ],
            },

            3: {
                "title": "Recommend model improvements",
                "message": (
                    "Your investigation confirms that the training data is "
                    "imbalanced and the model has poor recall for customers "
                    "who churn. Alex asks you to propose a responsible "
                    "improvement plan before another deployment."
                ),
                "options": [
                    {
                        "id": "validate_improvements",
                        "label": "Apply an appropriate imbalance strategy, tune the decision threshold, and validate on unseen data",
                        "score": 10,
                        "feedback": (
                            "Excellent engineering judgment. You address "
                            "class imbalance, evaluate the right metrics, "
                            "and validate improvements on unseen data before "
                            "deployment."
                        ),
                        "skills": {
                            "machine_learning": 5,
                            "problem_solving": 5,
                            "critical_thinking": 5,
                        },
                        "state_updates": {
                            "final_action": "validated_model_improvement",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "deploy_without_testing",
                        "label": "Deploy the modified model immediately",
                        "score": 1,
                        "feedback": (
                            "Deploying without validation is risky. A model "
                            "that improves one metric may perform worse in "
                            "other important areas."
                        ),
                        "skills": {
                            "machine_learning": 1,
                            "problem_solving": 0,
                            "critical_thinking": 0,
                        },
                        "state_updates": {
                            "final_action": "unvalidated_deployment",
                        },
                        "next_step": None,
                    },
                    {
                        "id": "ignore_errors",
                        "label": "Keep the existing model because its overall accuracy looks acceptable",
                        "score": 0,
                        "feedback": (
                            "Ignoring poor recall leaves the business exposed "
                            "to missed churn cases. Overall accuracy alone "
                            "does not establish that the model is reliable."
                        ),
                        "skills": {
                            "machine_learning": 0,
                            "problem_solving": 0,
                            "critical_thinking": 0,
                        },
                        "state_updates": {
                            "final_action": "ignored_minority_class_errors",
                        },
                        "next_step": None,
                    },
                ],
            },
        },
    },

    "cybersecurity-phishing-incident": {
        "career_slug": "cybersecurity-analyst",
        "career": "Cybersecurity Analyst",
        "title": "The Suspicious Login Incident",
        "description": (
            "Investigate a suspected phishing attack, identify compromised "
            "accounts, and recommend appropriate security measures."
        ),
        "steps": {
            1: {
                "title": "Investigate the security alert",
                "message": (
                    "It is 9:30 AM at SecureNet. Your security monitoring "
                    "system reports multiple employees receiving suspicious "
                    "emails asking them to verify their company accounts. "
                    "Several employees have clicked the links. Your manager, "
                    "Daniel, asks you to investigate. What do you do first?"
                ),
                "options": [
                    {
                        "id": "analyze_email",
                        "label": "Analyze the suspicious email, sender, links, and headers",
                        "score": 10,
                        "feedback": (
                            "Excellent. Analyzing the sender, headers, and "
                            "links helps establish whether the message is "
                            "a phishing attempt without exposing additional users."
                        ),
                        "skills": {
                            "threat_analysis": 5,
                            "incident_response": 5,
                            "risk_management": 3,
                        },
                        "state_updates": {"investigation": "email_analysis"},
                        "next_step": 2,
                    },
                    {
                        "id": "ask_employees",
                        "label": "Ask employees to forward the suspicious email",
                        "score": 5,
                        "feedback": (
                            "Employee reports can provide useful context, "
                            "but forwarding suspicious emails may expose "
                            "more people. Use a safe reporting process."
                        ),
                        "skills": {
                            "threat_analysis": 2,
                            "incident_response": 2,
                            "risk_management": 2,
                        },
                        "state_updates": {"investigation": "employee_reports"},
                        "next_step": 2,
                    },
                    {
                        "id": "ignore_alert",
                        "label": "Ignore the alert because no major damage has been reported",
                        "score": 0,
                        "feedback": (
                            "A lack of reported damage does not mean the "
                            "threat is harmless. Early investigation is essential."
                        ),
                        "skills": {
                            "threat_analysis": 0,
                            "incident_response": 0,
                            "risk_management": 0,
                        },
                        "state_updates": {"investigation": "ignored_alert"},
                        "next_step": 2,
                    },
                ],
            },
            2: {
                "title": "Contain the threat",
                "message": (
                    "Your analysis confirms that the email is a phishing "
                    "attempt. Two employees entered their credentials on "
                    "a fraudulent website. Daniel asks how you should "
                    "respond to reduce further risk."
                ),
                "options": [
                    {
                        "id": "contain_accounts",
                        "label": "Coordinate account protection, revoke active sessions, and block the malicious domain",
                        "score": 10,
                        "feedback": (
                            "Correct. Coordinated containment limits further "
                            "access while preserving evidence for investigation."
                        ),
                        "skills": {
                            "threat_analysis": 4,
                            "incident_response": 5,
                            "risk_management": 5,
                        },
                        "state_updates": {"containment": "accounts_and_domain_secured"},
                        "next_step": 3,
                    },
                    {
                        "id": "send_warning",
                        "label": "Warn employees not to click the suspicious link",
                        "score": 5,
                        "feedback": (
                            "Communication is important, but it does not "
                            "protect accounts that may already be compromised."
                        ),
                        "skills": {
                            "threat_analysis": 2,
                            "incident_response": 2,
                            "risk_management": 3,
                        },
                        "state_updates": {"containment": "warning_only"},
                        "next_step": 3,
                    },
                    {
                        "id": "delete_emails",
                        "label": "Delete the suspicious emails without preserving evidence",
                        "score": 2,
                        "feedback": (
                            "Removing the emails may reduce exposure, but "
                            "destroying evidence can make it harder to "
                            "understand the attack and identify affected users."
                        ),
                        "skills": {
                            "threat_analysis": 1,
                            "incident_response": 1,
                            "risk_management": 1,
                        },
                        "state_updates": {"containment": "evidence_not_preserved"},
                        "next_step": 3,
                    },
                ],
            },
            3: {
                "title": "Recommend security improvements",
                "message": (
                    "The affected accounts have been secured, and the "
                    "malicious domain has been blocked. Daniel asks you "
                    "to recommend measures that reduce the likelihood "
                    "of similar attacks in the future."
                ),
                "options": [
                    {
                        "id": "security_improvements",
                        "label": "Recommend phishing awareness training, multi-factor authentication, and improved email filtering",
                        "score": 10,
                        "feedback": (
                            "Excellent. Combining user awareness, stronger "
                            "authentication, and technical email controls "
                            "creates multiple layers of defense."
                        ),
                        "skills": {
                            "threat_analysis": 5,
                            "incident_response": 5,
                            "risk_management": 5,
                        },
                        "state_updates": {"final_action": "layered_security_improvements"},
                        "next_step": None,
                    },
                    {
                        "id": "training_only",
                        "label": "Provide employees with phishing awareness training only",
                        "score": 6,
                        "feedback": (
                            "Training is valuable, but relying on employees "
                            "alone leaves the organization without important "
                            "technical safeguards."
                        ),
                        "skills": {
                            "threat_analysis": 3,
                            "incident_response": 3,
                            "risk_management": 3,
                        },
                        "state_updates": {"final_action": "training_only"},
                        "next_step": None,
                    },
                    {
                        "id": "no_changes",
                        "label": "Make no changes because the immediate incident has been contained",
                        "score": 0,
                        "feedback": (
                            "Containment resolves the immediate threat, "
                            "but without preventive improvements the "
                            "organization remains vulnerable."
                        ),
                        "skills": {
                            "threat_analysis": 0,
                            "incident_response": 0,
                            "risk_management": 0,
                        },
                        "state_updates": {"final_action": "no_preventive_changes"},
                        "next_step": None,
                    },
                ],
            },
        },
    },

    "ui-ux-checkout-redesign": {
        "career_slug": "ui-ux-designer",
        "career": "UI/UX Designer",
        "title": "The Checkout Redesign Challenge",
        "description": (
            "Investigate checkout usability problems, improve the shopping "
            "experience, and validate design decisions through user testing."
        ),
        "steps": {
            1: {
                "title": "Identify usability problems",
                "message": (
                    "You have joined PixelCart as a junior UI/UX Designer. "
                    "The product manager reports that many customers abandon "
                    "their shopping carts during checkout. What do you do first?"
                ),
                "options": [
                    {
                        "id": "review_user_feedback",
                        "label": "Review user feedback, analytics, and checkout behavior",
                        "score": 10,
                        "feedback": (
                            "Excellent. Combining user feedback and behavioral "
                            "data helps identify the actual causes of friction "
                            "before proposing design changes."
                        ),
                        "skills": {
                            "user_research": 5,
                            "interaction_design": 3,
                            "usability_testing": 2,
                        },
                        "state_updates": {"research": "feedback_and_analytics"},
                        "next_step": 2,
                    },
                    {
                        "id": "inspect_competitors",
                        "label": "Study how competing online stores handle checkout",
                        "score": 6,
                        "feedback": (
                            "Competitor research provides useful inspiration, "
                            "but it does not replace understanding your own users."
                        ),
                        "skills": {
                            "user_research": 3,
                            "interaction_design": 2,
                            "usability_testing": 1,
                        },
                        "state_updates": {"research": "competitor_analysis"},
                        "next_step": 2,
                    },
                    {
                        "id": "change_colors",
                        "label": "Immediately change the checkout page colors and layout",
                        "score": 1,
                        "feedback": (
                            "Changing the interface without understanding the "
                            "problem can introduce new usability issues."
                        ),
                        "skills": {
                            "user_research": 0,
                            "interaction_design": 1,
                            "usability_testing": 0,
                        },
                        "state_updates": {"research": "assumption_based_changes"},
                        "next_step": 2,
                    },
                ],
            },
            2: {
                "title": "Improve the user experience",
                "message": (
                    "Your investigation reveals that customers are confused "
                    "by the lengthy checkout form and unexpected account "
                    "registration requirement. How should you improve the experience?"
                ),
                "options": [
                    {
                        "id": "simplify_checkout",
                        "label": "Simplify the form, offer guest checkout, and clarify each step",
                        "score": 10,
                        "feedback": (
                            "Excellent. Reducing unnecessary steps and giving "
                            "users clear choices makes checkout easier to complete."
                        ),
                        "skills": {
                            "user_research": 3,
                            "interaction_design": 5,
                            "usability_testing": 2,
                        },
                        "state_updates": {"design": "simplified_guest_checkout"},
                        "next_step": 3,
                    },
                    {
                        "id": "add_instructions",
                        "label": "Keep the existing form but add more instructions",
                        "score": 5,
                        "feedback": (
                            "Instructions can reduce confusion, but simplifying "
                            "the underlying experience is usually more effective."
                        ),
                        "skills": {
                            "user_research": 2,
                            "interaction_design": 3,
                            "usability_testing": 1,
                        },
                        "state_updates": {"design": "additional_instructions"},
                        "next_step": 3,
                    },
                    {
                        "id": "add_more_fields",
                        "label": "Add more required fields to collect additional customer information",
                        "score": 0,
                        "feedback": (
                            "Adding unnecessary fields increases friction and "
                            "may make customers even more likely to abandon checkout."
                        ),
                        "skills": {
                            "user_research": 0,
                            "interaction_design": 0,
                            "usability_testing": 0,
                        },
                        "state_updates": {"design": "increased_form_complexity"},
                        "next_step": 3,
                    },
                ],
            },
            3: {
                "title": "Validate the redesign",
                "message": (
                    "Your redesigned checkout is ready. Before releasing it "
                    "to all customers, the product manager asks how you will "
                    "evaluate whether the changes actually improved usability."
                ),
                "options": [
                    {
                        "id": "conduct_usability_tests",
                        "label": "Conduct usability tests with representative users and measure task completion",
                        "score": 10,
                        "feedback": (
                            "Excellent. Usability testing and measurable outcomes "
                            "help validate whether the redesign solves real user problems."
                        ),
                        "skills": {
                            "user_research": 4,
                            "interaction_design": 3,
                            "usability_testing": 5,
                        },
                        "state_updates": {"validation": "user_testing_and_metrics"},
                        "next_step": None,
                    },
                    {
                        "id": "ask_team",
                        "label": "Ask the design team to review the new interface",
                        "score": 5,
                        "feedback": (
                            "Team feedback is useful, but representative users "
                            "provide more reliable evidence of real-world usability."
                        ),
                        "skills": {
                            "user_research": 2,
                            "interaction_design": 2,
                            "usability_testing": 2,
                        },
                        "state_updates": {"validation": "internal_review"},
                        "next_step": None,
                    },
                    {
                        "id": "release_immediately",
                        "label": "Release the redesign immediately without testing",
                        "score": 0,
                        "feedback": (
                            "Releasing without validation risks introducing "
                            "new problems that could negatively affect customers."
                        ),
                        "skills": {
                            "user_research": 0,
                            "interaction_design": 0,
                            "usability_testing": 0,
                        },
                        "state_updates": {"validation": "untested_release"},
                        "next_step": None,
                    },
                ],
            },
        },
    },
    "digital-marketing-campaign": {
        "career_slug": "digital-marketing-specialist",
        "career": "Digital Marketing Specialist",
        "title": "The Failing Ad Campaign",
        "description": (
            "Analyze an underperforming advertising campaign, improve audience "
            "targeting, and optimize marketing performance."
        ),
        "steps": {
            1: {
                "title": "Analyze campaign performance",
                "message": (
                    "You have joined BrightWave Marketing as a junior Digital "
                    "Marketing Specialist. A client's online advertising campaign "
                    "has generated many impressions but very few conversions. "
                    "Your manager, Sarah, asks you to investigate. What do you do first?"
                ),
                "options": [
                    {
                        "id": "analyze_metrics",
                        "label": "Review campaign analytics, conversion rates, click-through rates, and audience data",
                        "score": 10,
                        "feedback": (
                            "Excellent. Reviewing performance metrics and audience "
                            "behavior helps identify where the campaign is losing "
                            "potential customers."
                        ),
                        "skills": {
                            "campaign_analysis": 5,
                            "audience_targeting": 3,
                            "marketing_optimization": 2,
                        },
                        "state_updates": {"analysis": "data_driven_review"},
                        "next_step": 2,
                    },
                    {
                        "id": "review_creatives",
                        "label": "Review the advertising images, headlines, and messaging",
                        "score": 6,
                        "feedback": (
                            "Creative quality matters, but you should also examine "
                            "campaign metrics to understand the underlying problem."
                        ),
                        "skills": {
                            "campaign_analysis": 3,
                            "audience_targeting": 1,
                            "marketing_optimization": 2,
                        },
                        "state_updates": {"analysis": "creative_review"},
                        "next_step": 2,
                    },
                    {
                        "id": "increase_budget",
                        "label": "Immediately increase the advertising budget to get more impressions",
                        "score": 0,
                        "feedback": (
                            "Increasing spending without identifying the problem "
                            "could waste more of the client's marketing budget."
                        ),
                        "skills": {
                            "campaign_analysis": 0,
                            "audience_targeting": 0,
                            "marketing_optimization": 0,
                        },
                        "state_updates": {"analysis": "budget_increased_without_analysis"},
                        "next_step": 2,
                    },
                ],
            },
            2: {
                "title": "Improve audience targeting",
                "message": (
                    "Your analysis shows that the campaign is reaching a broad "
                    "audience, many of whom have little interest in the product. "
                    "Sarah asks how you would improve the targeting strategy."
                ),
                "options": [
                    {
                        "id": "refine_audience",
                        "label": "Use customer research, relevant interests, and audience segments to refine targeting",
                        "score": 10,
                        "feedback": (
                            "Excellent. Audience segmentation helps deliver relevant "
                            "messages to people who are more likely to become customers."
                        ),
                        "skills": {
                            "campaign_analysis": 2,
                            "audience_targeting": 5,
                            "marketing_optimization": 3,
                        },
                        "state_updates": {"targeting": "segmented_relevant_audience"},
                        "next_step": 3,
                    },
                    {
                        "id": "target_everyone",
                        "label": "Keep targeting a broad audience to maximize reach",
                        "score": 2,
                        "feedback": (
                            "Broad reach can increase visibility, but it may continue "
                            "to attract people who are unlikely to convert."
                        ),
                        "skills": {
                            "campaign_analysis": 1,
                            "audience_targeting": 1,
                            "marketing_optimization": 1,
                        },
                        "state_updates": {"targeting": "broad_audience"},
                        "next_step": 3,
                    },
                    {
                        "id": "copy_competitors",
                        "label": "Copy a competitor's audience targeting without researching your customers",
                        "score": 0,
                        "feedback": (
                            "Competitor research can provide inspiration, but "
                            "another company's audience may not match your client's customers."
                        ),
                        "skills": {
                            "campaign_analysis": 0,
                            "audience_targeting": 0,
                            "marketing_optimization": 0,
                        },
                        "state_updates": {"targeting": "copied_competitor_strategy"},
                        "next_step": 3,
                    },
                ],
            },
            3: {
                "title": "Optimize campaign results",
                "message": (
                    "The revised campaign is running with a more relevant audience. "
                    "Sarah asks how you will determine whether the changes are "
                    "successful and what to improve next."
                ),
                "options": [
                    {
                        "id": "measure_and_optimize",
                        "label": "Track conversions, cost per acquisition, and return on ad spend, then run controlled tests",
                        "score": 10,
                        "feedback": (
                            "Excellent. Measuring meaningful business outcomes "
                            "and testing changes supports continuous campaign improvement."
                        ),
                        "skills": {
                            "campaign_analysis": 4,
                            "audience_targeting": 3,
                            "marketing_optimization": 5,
                        },
                        "state_updates": {"optimization": "measurement_and_testing"},
                        "next_step": None,
                    },
                    {
                        "id": "measure_clicks",
                        "label": "Focus mainly on impressions and clicks to evaluate the campaign",
                        "score": 5,
                        "feedback": (
                            "Clicks and impressions are useful indicators, but "
                            "they do not necessarily show whether the campaign "
                            "is generating valuable conversions."
                        ),
                        "skills": {
                            "campaign_analysis": 3,
                            "audience_targeting": 2,
                            "marketing_optimization": 2,
                        },
                        "state_updates": {"optimization": "vanity_metrics"},
                        "next_step": None,
                    },
                    {
                        "id": "stop_campaign",
                        "label": "Stop the campaign immediately without evaluating the new results",
                        "score": 0,
                        "feedback": (
                            "Stopping without evaluating the changes prevents "
                            "you from learning whether the new strategy improved performance."
                        ),
                        "skills": {
                            "campaign_analysis": 0,
                            "audience_targeting": 0,
                            "marketing_optimization": 0,
                        },
                        "state_updates": {"optimization": "stopped_without_evaluation"},
                        "next_step": None,
                    },
                ],
            },
        },
    },

}


def get_scenario(scenario_id: str):
    return SCENARIOS.get(scenario_id)
