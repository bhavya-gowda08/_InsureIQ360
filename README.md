\# InsureIQ360 - Insurance Claims and Risk Analytics Platform



\## Project Overview



InsureIQ360 is an end-to-end insurance claims analytics and risk intelligence platform designed to process insurance data, identify potentially suspicious claims, prioritize investigations, and provide actionable insights through an interactive dashboard.



The platform combines Data Engineering, Machine Learning, real-time data streaming, workflow orchestration, and business analytics.



\## Key Features



\- \*\*Data Engineering:\*\* Processes insurance claims data using Databricks and dbt.

\- \*\*Medallion Architecture:\*\* Organizes data into Bronze, Silver, and Gold layers.

\- \*\*Risk Detection:\*\* Uses the Isolation Forest algorithm to identify anomalous claims.

\- \*\*Claim Prioritization:\*\* Categorizes investigation cases into Critical, High, Review, and Normal priorities.

\- \*\*Automation Engine:\*\* Automatically creates investigation cases for claims requiring attention.

\- \*\*Real-time Streaming:\*\* Uses Apache Kafka for data streaming.

\- \*\*Workflow Orchestration:\*\* Uses Apache Airflow to orchestrate data processing tasks.

\- \*\*REST API:\*\* Provides analytics through FastAPI.

\- \*\*Interactive Dashboard:\*\* Displays claims, risk summaries, investigation cases, notifications, and SLA reviews using React.



\## Technology Stack



| Category | Technologies |

|---|---|

| Programming | Python, SQL, JavaScript |

| Data Engineering | Databricks, dbt |

| Architecture | Medallion Architecture |

| Streaming | Apache Kafka |

| Orchestration | Apache Airflow |

| Machine Learning | Scikit-learn, Isolation Forest |

| Backend | FastAPI |

| Frontend | React, Vite |

| Database | Databricks SQL Warehouse |

| Containerization | Docker, Docker Compose |

| CI/CD | GitHub Actions |



\## System Architecture



The platform follows this high-level workflow:



1\. Insurance claims and related data are ingested into the data platform.

2\. Apache Kafka supports streaming data ingestion.

3\. Databricks processes data through the Bronze, Silver, and Gold layers.

4\. dbt performs SQL-based transformations and analytical modeling.

5\. Machine Learning identifies potentially anomalous claims.

6\. The automation engine creates investigation cases based on risk priorities.

7\. Apache Airflow orchestrates and monitors pipeline execution.

8\. FastAPI exposes processed analytics through REST endpoints.

9\. React displays the results through an interactive dashboard.



\## Medallion Architecture



\### Bronze Layer

Stores the ingested raw insurance data.



\### Silver Layer

Cleans, validates, and transforms the raw data.



\### Gold Layer

Contains business-ready analytical datasets, including:



\- Claim severity

\- Claim anomaly predictions

\- Repair exposure analysis

\- Claim risk intelligence

\- Investigation priorities

\- Investigation cases

\- SLA review candidates

\- Claim notifications



\## Machine Learning and Risk Intelligence



The project uses the Isolation Forest algorithm for anomaly detection.



The model identifies unusual claim patterns and generates anomaly predictions.



Investigation priorities are assigned using business rules:



\- \*\*Critical:\*\* Claims identified as anomalous with repair-related flags.

\- \*\*High:\*\* Anomalous claims without repair-related flags.

\- \*\*Review:\*\* Claims with repair-related flags but no anomaly flag.

\- \*\*Normal:\*\* Claims without either flag.



An anomaly is an indicator for investigation, not proof of insurance fraud.



\## Automation Engine



The automation engine identifies claims requiring investigation and creates investigation cases.



It uses claim identifiers to avoid duplicate case creation and preserves existing case statuses during subsequent processing.



\## Airflow Orchestration



Apache Airflow orchestrates the data pipeline.



The implemented workflow includes:



\- Bronze-to-Silver-to-Gold transformation

\- Silver data quality validation

\- Gold summary validation



\## Backend API



FastAPI provides the following endpoints:



| Endpoint | Purpose |

|---|---|

| `/api/claim-metrics` | Claim metrics |

| `/api/risk-summary` | Risk analytics summary |

| `/api/investigation-cases` | Investigation cases |

| `/api/claims/{claim\_id}/risk` | Individual claim risk details |

| `/api/notifications` | Notification records |

| `/api/sla-reviews` | SLA review candidates |



API documentation: `http://localhost:8000/docs`



\## Frontend Dashboard



The React dashboard provides:



\- Claim analytics

\- Risk summary

\- Investigation case management

\- Individual claim risk details

\- Notification monitoring

\- SLA review information



Frontend URL: `http://localhost:5173`



\## Docker Setup



The project uses Docker Compose to run the application services.



\### Build Docker images



```bash

docker compose build

```



\### Start services



```bash

docker compose up -d

```



\### Check running containers



```bash

docker ps

```



\### Stop application services



```bash

docker compose down

```



Note: Airflow and Kafka are also configured through their respective service configurations. Follow their setup instructions when running them independently.



\## GitHub Actions – CI Pipeline



GitHub Actions automatically executes checks when code is pushed to the main branch or a pull request is created.



The workflow performs:



\- Python syntax validation

\- Frontend dependency installation

\- ESLint validation

\- React production build



Workflow configuration: `.github/workflows/ci.yml`



\## Project Structure



```text

InsureIQ360/

│

├── airflow/

│   └── dags/

│

├── automation/

│   └── claim\_investigation\_engine.py

│

├── backend/

│   ├── main.py

│   └── databricks\_reader.py

│

├── frontend/

│   └── src/

│       ├── App.jsx

│       ├── App.css

│       └── api.js

│

├── kafka/

│

├── ml/

│   └── anomaly\_detection.py

│

├── models/

│   ├── claim\_summary.sql

│   ├── risk\_summary.sql

│   └── insureiq360\_tests.yml

│

├── notifications/

│   └── send\_notifications.py

│

├── streaming/

│

├── tests/

│

├── .github/

│   └── workflows/

│       └── ci.yml

│

├── dbt\_project.yml

├── docker-compose.yml

├── requirements.txt

└── README.md

```



\## Running the Application



Prerequisites:



\- Python 3.11

\- Node.js 22

\- Docker Desktop

\- Databricks workspace and SQL Warehouse

\- Required environment variables configured in `.env`



Configure the required credentials locally in `.env`. Never commit this file to GitHub.



Build and start the services using Docker Compose.



Access the dashboard at `http://localhost:5173` and API documentation at `http://localhost:8000/docs`.



\## Project Outcomes



The platform demonstrates an end-to-end data engineering workflow that combines:



\- Data ingestion and transformation

\- Medallion architecture

\- SQL analytics and data quality checks

\- Machine Learning-based anomaly detection

\- Automated investigation case generation

\- Streaming and orchestration

\- REST API development

\- Interactive business intelligence dashboards

\- Containerization and continuous integration



\## Repository



GitHub: https://github.com/bhavya-gowda08/\_InsureIQ360.git



\## Disclaimer



This is an educational and portfolio project. Anomaly detection results and investigation priorities are analytical indicators and should be reviewed by authorized insurance personnel before making business decisions.

