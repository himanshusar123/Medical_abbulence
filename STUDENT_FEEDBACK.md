# MediTrack Troubleshooting & Feedback Guide

Hello! Here is the feedback and the solutions implemented to fix the issues you were facing when running the **MediTrack Real-Time Ambulance Monitoring** pipeline.

---

## 🔍 Identified Issues & Solutions

### 1. Kafka Container Crash: Missing `KAFKA_PROCESS_ROLES` Environment Variable
* **Symptom**: The Kafka container (`meditrack-kafka-1`) started but exited immediately with exit code `1`. Checking container logs (`docker logs meditrack-kafka-1`) showed:
  ```text
  Error: environment variable "KAFKA_PROCESS_ROLES" is not set
  ```
* **Root Cause**: Your `docker-compose.yml` was configured to use `image: confluentinc/cp-kafka:latest`. Recently, the `latest` tag in Confluent Platform defaults to KRaft mode (which requires KRaft-specific environment variables like `KAFKA_PROCESS_ROLES`). However, your composition was configured to use Zookeeper. This mismatch caused the container startup checks to fail.
* **Solution**: Pinned the Docker images in `docker-compose.yml` to a stable older version (`7.4.0`) that supports Zookeeper out-of-the-box:
  ```yaml
  zookeeper:
    image: confluentinc/cp-zookeeper:7.4.0
  kafka:
    image: confluentinc/cp-kafka:7.4.0
  ```
  *(Note: It is always a best practice to pin specific versions rather than using `:latest` to avoid unexpected breaking updates.)*

---

### 2. SQLite Directory Operational Error
* **Symptom**: When executing `database.py` or `consumer.py`, it threw an error:
  ```text
  sqlite3.OperationalError: unable to open database file
  ```
* **Root Cause**: The connection string `"data/meditrack.db"` assumes that the `data/` directory already exists. SQLite does not automatically create parent directories, causing the file write to fail.
* **Solution**: Added code at the top of both files to ensure the directory is created programmatically before opening the connection:
  ```python
  import os
  os.makedirs("data", exist_ok=True)
  ```

---

### 3. Streamlit UI Dashboard Implementation
* **Task**: Create a live Dashboard under `dashboard.py`.
* **Solution**: Developed a premium, glassmorphic dark-themed operations dashboard utilizing:
  - **Auto-Refreshing**: Periodically re-runs queries every few seconds using `st.rerun()` to fetch the latest ambulance dispatches.
  - **KPI Metric Cards**: Real-time stats for Total Cases, Critical Patients, Average ETA, and Active Transit count.
  - **Plotly Charts**: Real-time distribution charts for *Cases by City* (horizontal bar) and *Hospital Load Distribution* (donut chart).
  - **Live Table**: Table containing the latest 15 events, color-coded by patient priority (e.g. Critical rows highlighted in Red).
  - **Sidebar Filters**: Selectable checkboxes to filter by City, Priority, or Status.

---

## 🚀 How to Run the Completed System

Follow these steps in your terminal inside the project directory:

1. **Start Kafka and Zookeeper (Docker)**:
   ```bash
   docker-compose up -d
   ```
   *(Verify both containers are running using `docker ps`)*

2. **Initialize SQLite Database Table**:
   ```bash
   python database.py
   ```

3. **Start the Consumer (to listen and persist events)**:
   ```bash
   python consumer.py
   ```

4. **Start the Producer (to generate and stream events)**:
   ```bash
   python producer.py
   ```

5. **Start the Streamlit Dashboard**:
   ```bash
   streamlit run dashboard.py
   ```
   This will automatically launch the browser at `http://localhost:8501`.
