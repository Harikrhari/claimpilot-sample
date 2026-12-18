# Harikrishnan Rajaram · Multicloud and AI solution architect

**I design multicloud and AI systems your team can build.**

Principal solution architect · Azure, AWS, Google Cloud · GenAI and agentic AI

I'm Harikrishnan Rajaram, an enterprise solution architect with more than 20 years of hands-on work, from writing .NET and SQL in 2001 to leading production agentic AI programs today. I've provided solution consulting to more than 20 Fortune 500 companies across banking, healthcare, retail, logistics, insurance and utilities.

I work across Azure, AWS and Google Cloud, and across Claude, ChatGPT, Gemini and Grok. I start from the business problem, then pick the cloud, model and data platform that fit it.

**I take on part-time solution consulting engagements, working remotely.**

📧 **Email me: [hexperformance@hex.com](mailto:hexperformance@hex.com?subject=Solution%20consulting%20enquiry)** · Philadelphia area, working remotely across the US

| 20+ | 20+ | 3 | 25+ |
| :-: | :-: | :-: | :-: |
| years building enterprise systems | Fortune 500 companies advised | cloud and AI practices built from scratch | architects mentored |

---

## How I engage

I take on part-time engagements. I design the architecture and write the code. **Implementing it is up to your team**, and every engagement comes with an **implementation document that guides your team step by step**, from setup and configuration to testing and moving to production.

Every engagement includes:

- Architecture design across the clouds and models that fit your problem
- Infrastructure as code
- Working code with realistic synthetic data, so no access to your real data is needed
- A step-by-step implementation guide your team follows to switch to real sources and go live

| 1. Frame the problem | 2. Compare options | 3. Architect and code | 4. Write the guide | 5. Your team implements |
| --- | --- | --- | --- | --- |
| We agree on the business outcome and the constraints first. | Clouds, models and platforms weighed on cost, speed and compliance. | Architecture, working code and realistic synthetic data. | A step-by-step implementation document covering setup, configuration, testing and go-live. | You follow the guide and switch the config to your real sources; you own it from day one. |

**See an example:** [ClaimPilot](https://github.com/Harikrhari/claimpilot-sample), a sample package for GenAI insurance claims decision support across Azure, AWS and Google Cloud, with its code, infrastructure and synthetic data.

---

## Reference architecture

```
   Azure                 AWS                    Google Cloud
   regulated primary     DR and isolated lanes  analytics and training
        \                    |                     /
         +-------------------+--------------------+
                             |
            Governed data platform
            lakehouse · data mesh · contracts · lineage · vector store
                             |
            Agent layer: intake · reasoning · tools · decision
            Claude | GPT | Gemini, with a router that picks a model per task
                             |
   Guardrails · PII redaction · grounding checks · audit trail · human review
```

---

## Certifications

- Google Professional Cloud Architect
- Google Professional Data Engineer
- AWS Solutions Architect, Professional
- Azure Solutions Architect (AZ-305)
- Azure AI Engineer (AI-102)
- Databricks Certified Data Engineer Professional
- Claude architect certification (Anthropic)
- Certified ScrumMaster (Scrum Alliance)
- Microsoft MCSD, MCAD, MCSE, MCP

---

## Flagship programs

Client names stay private; the work speaks for itself.

| Industry | Program | Outcome |
| --- | --- | --- |
| Logistics | Hadoop to Google Cloud migration with production agentic AI: lakehouse and data mesh across 10+ business domains, multi-agent workflows routing across Claude, GPT and Gemini, Azure and AWS for DR | 40% higher platform throughput · fraud model at 94%+ precision |
| Banking | Claims and dispute decisions inside a regulated perimeter: auditable agent pipeline for intake, eligibility, fraud checks and decision rationale on Azure, AWS and Google Cloud with GDPR and SOC 2 guardrails | Claims handled in minutes instead of hours · 35% faster deployments |
| Retail pharmacy | Conversational AI for stores, web and mobile: analytics backbone with demand forecasting, plus a multimodal Gemini, GPT and Vertex AI assistant | 40% lower query cost · 60% operational savings · 99.9% uptime |
| Payments and financial services | Unified cloud management platform on Google Cloud and an AWS Bedrock helpdesk agent with retrieval, caching and guardrails | Helpdesk agent promoted from prototype to production |
| Medical devices and healthcare | Real-time device monitoring on Azure: FHIR health data services, IoT monitoring, Azure OpenAI clinical documentation and predictive maintenance, built for HIPAA | Guardrailed AI outputs aligned to clinical safety review |
| Insurance | Claims and policy platform modernization on DuckCreek, with rules engines and claims modules moved to Azure, plus a Medicare Part D agent portal on Azure | Legacy integration replaced with cloud services |
| Utilities | AWS modernization and smart-meter analytics with usage forecasting, backed by cost and return studies | Feasibility studies that turned into multi-year programs |
| Field service software | Cloud-native field service platform: event-driven CRM, inventory and ERP integration, mobile workforce app, automated dispatch to invoicing on Azure | 35% shorter cycle times · 40% more dispatch capacity |

## 15 more programs at enterprise scale

Real-time data, GenAI and three clouds, often in the same program.

| Industry | Program | Outcome |
| --- | --- | --- |
| Logistics | Real-time fraud detection on streaming claims with BigQuery ML, Vertex AI and Pub/Sub, on a pipeline processing millions of events a day | 94%+ precision · millions in fraudulent payouts stopped each year |
| Logistics | Claude multi-agent claims resolution with production RAG: intake, evidence, policy lookup and decision agents on LangGraph with pgvector and Azure Cognitive Search | Sub-second retrieval across millions of documents |
| Logistics | Gemini multimodal claims and label understanding, with Vertex AI Agent Builder using a 1M+ token context | Whole claim packets reasoned over in a single call |
| Logistics | Voice and text GenAI across Google Cloud, Azure and AWS: Vertex AI with GPT-4o, multi-agent RAG on Cloud Composer and Azure Service Bus, Vision AI damage scoring | Manual claims handling cut by more than 40% |
| Customer care | Contact center AI with Dialogflow CX, Agent Assist, Conversational Insights and Vertex AI virtual agents | Higher first-call resolution on high-volume lines |
| Cross-industry | Enterprise AI guardrails and red-team framework: prompt-injection defense, schema-validated outputs, PII redaction, jailbreak testing, groundedness scoring, bias audits and drift dashboards | Adopted as the delivery standard for every AI engagement |
| Retail pharmacy | Teradata, Ab Initio and BI consolidated onto Azure, Databricks and Snowflake, with medication demand forecasting and adherence models | 30% faster data processing · fewer stockouts |
| Retail pharmacy | AI shopping for web and mobile: multimodal Gemini product and label search, Vertex AI next-best-offer, AWS Personalize and SageMaker targeting | Higher digital conversion · lower pharmacy call volume |
| Banking | Real-time risk analytics on Azure Synapse and Databricks, regulatory reporting, feature stores and card spending prediction | AI-ready feature stores for fraud and GenAI models |
| Banking | Full data center exit to Google Cloud VMware Engine, with integrations and firewall rules for a clean lift and shift | Data center exited onto Google Cloud |
| Manufacturing | Microsoft Fabric platform on a common data model for ERP, SAP and Stibo product data, with a working proof of concept | Early Fabric adoption, proven with a working POC |
| Medical device manufacturing | GenAI operations for production-line anomaly detection and automated compliance summaries | Defects flagged earlier · compliance paperwork automated |
| Retail, food chain and insurance | Dataflow jobs managing a 213 PB data lake with BigQuery and Redshift Spectrum, plus a data mesh blueprint with federated GDPR governance | 213 PB governed under GDPR |
| Building materials | Migration of business-critical applications to Google Cloud and Azure with IoT event pipelines and BigQuery analytics | Measurable infrastructure cost reduction |
| Telecom and insurance | Azure modernization of SAP, Oracle and BizTalk integration estates for Fortune 500 enterprises | Lower operating cost on modernized estates |

---

## What I can do for you

- **Multicloud architecture:** target architectures across Azure, AWS and Google Cloud, landing zones, DR, cost and security design.
- **GenAI and agentic AI:** RAG, multi-agent orchestration, model selection and routing across Claude, GPT, Gemini and Grok.
- **Responsible AI guardrails:** PII redaction, grounding checks, jailbreak resistance, audit trails and human review steps.
- **Data platforms:** lakehouse, data mesh and warehouse design on Databricks, Snowflake, BigQuery and Synapse.
- **Cloud migration and modernization:** Hadoop, .NET and legacy estates moved to the cloud and refactored to cloud-native services.
- **DevSecOps and IaC:** Terraform, GitHub Actions, Azure DevOps and database CI/CD designs so your team can ship changes safely.
- **.NET and C# application architecture:** .NET Core, C#, ASP.NET, Blazor and Angular apps, microservices and REST APIs, designed or refactored for Azure.
- **Azure OpenAI and Semantic Kernel:** GenAI apps built on Azure OpenAI and Semantic Kernel inside your Microsoft estate, with GitHub Copilot to speed up delivery.
- **Microsoft 365, SharePoint and integration:** SharePoint, Office 365 integration, BizTalk and Azure AD identity, connected cleanly to your cloud services.
- **Microsoft Fabric and Power BI:** Fabric data platforms on a common data model, with Synapse, Data Factory and Power BI reporting.

---

## Let's talk about your project

Tell me what you're trying to build or fix. I'll reply with a few questions and an outline of how I'd approach it, including the artifacts you'd get.

📧 **[hexperformance@hex.com](mailto:hexperformance@hex.com?subject=Solution%20consulting%20enquiry)**
