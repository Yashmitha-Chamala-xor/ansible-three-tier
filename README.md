# StockFlow – Three-Tier Application Deployment Using Ansible

## 1. Project Overview

StockFlow is a three-tier application deployment project implemented using Ansible on AWS EC2 instances.

The infrastructure is divided into three layers: Web Server, Application Server, and Database Server. Ansible automates the configuration and deployment of these servers from a centralized Control Node.

### Project Objectives

- Configure passwordless SSH authentication.
- Organize Ansible configuration and inventory.
- Implement reusable Ansible roles.
- Configure separate Web, Application, and Database servers.
- Use variables, Jinja2 templates, and handlers.
- Secure sensitive information using Ansible Vault.
- Automate deployment and validate the infrastructure.

## 2. Architecture Diagram

```mermaid
flowchart TB
    U["User / Browser"]

    subgraph AWS["AWS EC2 Infrastructure"]
        C["Ansible Control Node<br/>10.0.1.20"]

        W["Web Server<br/>Nginx<br/>10.0.1.10"]
        A["Application Server<br/>Flask + Gunicorn<br/>10.0.2.10"]
        D["Database Server<br/>MySQL<br/>10.0.3.10"]

        C -. "SSH / Ansible" .-> W
        C -. "SSH / Ansible" .-> A
        C -. "SSH / Ansible" .-> D

        W -->|"HTTP / Reverse Proxy"| A
        A -->|"MySQL :3306"| D
    end

    U -->|"HTTP :80"| W
```

### Architecture Workflow

- The Ansible Control Node connects to all managed servers using SSH.
- Ansible executes the respective roles on each server.
- Nginx handles incoming HTTP requests.
- The Application Server processes requests using Flask and Gunicorn.
- The Database Server stores application data using MySQL.

## 3. AWS Inventory Details

The project uses four Ubuntu EC2 instances.

| Instance | Inventory Group | Private IP | Responsibility |
|---|---|---|---|
| yashu-ansible | Control Node | 10.0.1.20 | Runs Ansible playbooks |
| yashu-web | webservers | 10.0.1.10 | Nginx configuration |
| yashu-app | appservers | 10.0.2.10 | Application deployment |
| yashu-database | dbservers | 10.0.3.10 | MySQL configuration |

### Inventory Configuration

File: `inventory/hosts.ini`

```ini
[webservers]
web01 ansible_host=10.0.1.10

[appservers]
app01 ansible_host=10.0.2.10

[dbservers]
db01 ansible_host=10.0.3.10

[all:vars]
ansible_user=ubuntu
ansible_ssh_private_key_file=/home/ubuntu/.ssh/yashu-managed-key.pem
```

The inventory organizes managed servers into logical groups, allowing Ansible to execute tasks on specific server tiers.

## 4. Ansible Project Structure

```text
ansible-three-tier/
│
├── ansible.cfg
│
├── inventory/
│   ├── hosts.ini
│   └── group_vars/
│       └── all/
│           ├── main.yml
│           └── vault.yml
│
├── playbooks/
│   └── site.yml
│
└── roles/
    ├── webserver/
    │   ├── tasks/
    │   ├── handlers/
    │   ├── defaults/
    │   └── templates/
    │
    ├── appserver/
    │   ├── tasks/
    │   ├── handlers/
    │   ├── defaults/
    │   └── templates/
    │
    └── database/
        ├── tasks/
        ├── handlers/
        ├── defaults/
        └── templates/
```

### Important Configuration Files

| File | Description |
|---|---|
| `ansible.cfg` | Defines Ansible execution settings. |
| `hosts.ini` | Contains managed server details and groups. |
| `group_vars/all/main.yml` | Stores common configuration variables. |
| `group_vars/all/vault.yml` | Stores encrypted sensitive information. |
| `playbooks/site.yml` | Main playbook that executes all roles. |

## 5. Ansible Roles and Responsibilities

The project uses three reusable roles to separate infrastructure configuration.

### Web Server – `webserver`

- Installs Nginx.
- Deploys Nginx configuration using Jinja2 templates.
- Configures reverse proxy communication with the Application Server.
- Starts and enables the Nginx service.
- Uses handlers to restart Nginx when configuration changes.

### Application Server – `appserver`

- Installs Python and required dependencies.
- Creates application user and directories.
- Configures the Python virtual environment.
- Deploys the Flask application.
- Configures Gunicorn using a systemd service.
- Configures database connection variables securely.
- Starts and enables the application service.

### Database Server – `database`

- Installs MySQL Server.
- Configures MySQL using a Jinja2 template.
- Starts and enables the MySQL service.
- Creates the StockFlow database.
- Creates the application database user.
- Configures the required MySQL authentication plugin.

## 6. Ansible Concepts Implemented

| Concept | Implementation |
|---|---|
| Passwordless SSH | SSH key-based authentication from Control Node to managed servers. |
| Inventory | Groups servers into Web, Application, and Database tiers. |
| Variables | Stores reusable configuration values. |
| Roles | Separates configuration into three reusable components. |
| Tasks | Automates package installation and server configuration. |
| Templates | Generates dynamic Nginx, MySQL, and application configuration files. |
| Handlers | Restarts services when configuration changes. |
| Ansible Vault | Encrypts sensitive credentials. |

## 7. Playbook Execution

Main playbook: `playbooks/site.yml`

The playbook executes the roles in the following order:

1. Database Server configuration.
2. Application Server deployment.
3. Web Server configuration.

### Example

```yaml
---
- name: Configure StockFlow database server
  hosts: dbservers
  become: true
  roles:
    - database

- name: Deploy StockFlow application server
  hosts: appservers
  become: true
  roles:
    - appserver

- name: Configure StockFlow web server
  hosts: webservers
  become: true
  roles:
    - webserver
```

## 8. Steps to Execute the Playbook

Execute these commands from the Ansible Control Node.

### Step 1: Navigate to the project directory

```bash
cd ~/ansible-three-tier
```

### Step 2: Activate the virtual environment

```bash
source .venv/bin/activate
```

### Step 3: Verify Ansible installation

```bash
ansible --version
```

### Step 4: Verify inventory

```bash
ansible-inventory --graph
```

### Step 5: Test SSH connectivity

```bash
ansible all -m ping
```

### Step 6: Check playbook syntax

```bash
ansible-playbook playbooks/site.yml --syntax-check
```

### Step 7: Execute the complete deployment

```bash
ansible-playbook playbooks/site.yml --ask-vault-pass
```

Ansible prompts for the Vault password and executes the three roles on their respective managed servers.

## 9. Validation and Testing

After deployment, the following checks are performed.

### Check server connectivity

```bash
ansible all -m ping
```

### Check Nginx service

```bash
ansible webservers -b -m command -a "systemctl is-active nginx"
```

### Check Application service

```bash
ansible appservers -b -m command -a "systemctl is-active stockflow"
```

### Check MySQL service

```bash
ansible dbservers -b -m command -a "systemctl is-active mysql"
```

### Validate Nginx configuration

```bash
ansible webservers -b -m command -a "nginx -t"
```

### Test application access

```bash
curl -I http://<WEB_SERVER_PUBLIC_IP>
```

### Verify idempotency

Execute the playbook again:

```bash
ansible-playbook playbooks/site.yml --ask-vault-pass
```

Ansible should report no unnecessary changes when the infrastructure is already in the desired state.

## 10. Key Features

- AWS EC2-based three-tier architecture.
- Centralized Ansible automation.
- Passwordless SSH authentication.
- Organized inventory and group variables.
- Reusable role-based configuration.
- Jinja2 templates and event-driven handlers.
- Secure credential management using Ansible Vault.
- Automated deployment and validation.
- Idempotent infrastructure configuration.

## 11. Conclusion

This project demonstrates infrastructure automation using Ansible on AWS. By implementing separate roles for Web, Application, and Database servers, the deployment becomes modular, reusable, and easier to maintain.

The project demonstrates practical usage of Ansible inventory, variables, roles, templates, handlers, SSH authentication, and Ansible Vault in a real-world cloud deployment.

**Technology Stack:** AWS EC2 | Ubuntu | Ansible | SSH | Nginx | Flask | Gunicorn | MySQL | Jinja2 | Ansible Vault
