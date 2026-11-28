# Course 5: Configuration Management and the Cloud
## Module 4: Managing Cloud Instances at Scale — Complete Study Notes

---

## 1. Building Scalable & Fault-Tolerant Cloud Architectures

When applications grow beyond a few servers, manually creating or SSH-ing into individual VMs no longer scales. Instead, cloud architectures rely on **horizontal scaling**, **load balancing**, and **automated orchestration**.

### Vertical Scaling vs. Horizontal Scaling
| Feature | Vertical Scaling (Scaling Up) | Horizontal Scaling (Scaling Out) |
| :--- | :--- | :--- |
| **How It Works** | Upgrading an existing VM to a larger machine type (more vCPUs, more RAM). | Adding more identical VM instances behind a load balancer. |
| **Limitations** | Hits a hard physical/cloud hardware ceiling; usually requires VM downtime during resize; leaves a **Single Point of Failure (SPOF)**. | Virtually limitless capacity; zero downtime as instances are added or removed; high fault tolerance. |

### Core Components of High-Availability Web Architecture
* **Managed Instance Groups (MIGs):**
  * Collections of identical VM instances created from a single **Instance Template**.
  * **Key Capabilities:**
    * **Autoscaling:** Automatically adds or removes VMs based on real-time metrics (CPU utilization, HTTP load balancing capacity, or Cloud Monitoring metrics).
    * **Autohealing:** Continuously monitors instance health checks and automatically recreates any VM that crashes or stops responding.
    * **Multi-Zone Deployment:** Distributes VMs across multiple zones within a region so an entire data center outage does not take down your application.
* **Cloud Load Balancing:**
  * Acts as a single front-end entry point (one global or regional IP address) that distributes incoming user traffic evenly across all healthy VMs in your backend instance groups.
  * Automatically stops routing traffic to unhealthy instances until autohealing replaces them.
* **Content Delivery Networks (Cloud CDN) & Caching:**
  * Caches static content (images, CSS, JS, videos) at edge locations geographically close to end users, lowering latency and reducing load on backend web servers.

---

## 2. Cloud Orchestration & Declarative Infrastructure

### Configuration Management vs. Orchestration
* **Configuration Management (e.g., Puppet, Ansible):** Focuses on configuring the **software and state inside** existing operating systems (installing packages, placing config files, starting services).
* **Orchestration (e.g., Terraform, Google Cloud Deployment Manager):** Focuses on provisioning, connecting, and managing the lifecycle of the **underlying cloud infrastructure itself** (VMs, networks, subnets, firewalls, load balancers, storage buckets) via cloud provider **APIs**.

### Declarative vs. Imperative Approaches
* **Imperative ("How to do it"):** Step-by-step procedural commands (e.g., bash scripts running `gcloud compute instances create ...` one command after another). You must manually track current state and handle errors if a step already ran.
* **Declarative ("What the end state should be"):** You write a configuration file describing the desired final architecture (e.g., *"I want 3 e2-medium VMs behind an HTTP load balancer"*). The orchestration engine inspects current cloud state via APIs and automatically computes the steps needed to create, update, or delete resources to match your declaration.

### Infrastructure as Code (IaC) Workflow
1. **Write Configuration:** Define infrastructure in version-controlled text files (`.tf` HCL files for Terraform, or `.yaml`/Jinja2 templates).
2. **Preview / Plan:** Run a dry-run (`terraform plan`) to inspect exact additions, changes, and deletions before touching live infrastructure.
3. **Apply:** Execute the plan (`terraform apply`) to provision resources automatically via cloud APIs.
4. **Update & Rollback:** Modify configuration files in Git and re-apply—or revert a bad Git commit and re-apply to roll back infrastructure cleanly.

---

## 3. Cloud Monitoring, Logging & Incident Management

Running fleets of ephemeral VMs at scale requires centralized observability because individual VMs can be created or terminated at any moment.

### Centralized Observability (Google Cloud Operations Suite)
* **Cloud Logging:**
  * Aggregates system logs, application logs (`syslog`, web server access/error logs), and audit logs from all VM instances into one searchable central stream—preserving forensic evidence even after an autoscaled VM is destroyed.
* **Cloud Monitoring:**
  * Collects real-time performance metrics (CPU usage, memory, disk I/O, network traffic, HTTP request latency) across all instances and services.
  * Powers **Alerting Policies** (notifying on-call engineers via email, Slack, or PagerDuty when thresholds are breached) and **Uptime Checks** (probing public endpoints from around the world).

### Handling Production Incidents at Scale
1. **"Stop the Bleeding" (Immediate Containment):**
   * Priority #1 is restoring user-facing service availability—not spending hours debugging live in production.
   * Tactical actions: **Roll back** to the previous known-good deployment/template, route traffic away from a failing region, or scale up capacity.
2. **Root Cause Investigation:**
   * Once traffic is healthy, analyze centralized logs, metric spikes, and recent code/configuration changes to pinpoint why the failure occurred.
3. **Blameless Postmortem:**
   * Document the incident **summary, timeline, root cause, user impact, and concrete action items** without blaming individuals. Focus on fixing systemic gaps (missing alerts, missing automated tests, lack of canary rollouts).

---

## 4. Practical CLI & Architecture Patterns (`gcloud`)

```bash
# 1. Create a Managed Instance Group (MIG) from an Instance Template
gcloud compute instance-groups managed create web-mig \
  --base-instance-name web-vm \
  --template vm1-template \
  --size 2 \
  --zone us-central1-a

# 2. Configure Autoscaling on the Managed Instance Group (min 2, max 10 VMs at 60% CPU)
gcloud compute instance-groups managed set-autoscaling web-mig \
  --zone us-central1-a \
  --min-num-replicas 2 \
  --max-num-replicas 10 \
  --target-cpu-utilization 0.60

# 3. Perform a Rolling Update to a new Instance Template with zero downtime
gcloud compute instance-groups managed rolling-action start-update web-mig \
  --version template=vm1-template-v2 \
  --zone us-central1-a
```

---

## 5. Course 5 Final Capstone & Exam Quick-Reference

| Topic / Scenario | Key Rule / Best Practice |
| :--- | :--- |
| **Handling massive traffic spikes with high availability** | Use **Horizontal Scaling** (Managed Instance Groups) + **Load Balancer** across multiple zones. |
| **Automatically replacing crashed or unresponsive VMs** | Configure **Health Checks** and **Autohealing** on the Managed Instance Group. |
| **Orchestration vs. Configuration Management** | **Orchestration** (Terraform) provisions cloud infrastructure via APIs; **Configuration Management** (Puppet) configures OS software/files inside VMs. |
| **Declarative vs. Imperative IaC** | **Declarative** defines *what* desired end state you want; **Imperative** lists step-by-step commands of *how* to build it. |
| **Preventing bad updates from breaking 100% of production** | Use **Canary deployments** or **Rolling updates** (updating a small percentage of instances first). |
| **Preserving logs from autoscaled VMs that get deleted** | Stream logs to a **centralized logging service** (Cloud Logging) rather than storing them only on local VM disks. |
| **First priority during a major cloud outage** | **"Stop the bleeding"** (restore service immediately via rollback or traffic rerouting) before investigating root cause. |
| **Core principle of a post-incident review** | **Blameless postmortem** focused on systemic improvements and preventive action items. |
