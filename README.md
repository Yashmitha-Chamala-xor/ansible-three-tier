StockFlow – AWS Three-Tier Deployment Using Ansible
Project Overview
StockFlow is a retail inventory and order management application deployed on AWS using Ansible automation.
The project implements a three-tier architecture consisting of:
Web Tier: Nginx reverse proxy.
Application Tier: Python Flask application served using Gunicorn.
Database Tier: MySQL 8.4 database.
Ansible is used to automate infrastructure configuration, software installation, application deployment, and service management.
APT-Cacher-NG is configured on the Ansible control node to provide package caching for managed EC2 instances without requiring a NAT Gateway.
Architecture Diagram
flowchart TB
    U["Users / Web Browser"]
    WEB["Web Tier<br/>Nginx<br/>EC2: 10.0.1.10<br/>Port 80"]
    APP["Application Tier<br/>Flask + Gunicorn<br/>EC2: 10.0.2.10<br/>Port 5000"]
    DB[("Database Tier<br/>MySQL 8.4<br/>EC2: 10.0.3.10<br/>Port 3306")]
 
    CONTROL["Ansible Control Node<br/>10.0.1.20"]
    CACHE["APT-Cacher-NG<br/>Port 3142"]
 
    U --> WEB
    WEB --> APP
    APP --> DB
 
    CONTROL --> WEB
    CONTROL --> APP
    CONTROL --> DB
    CONTROL --> CACHE
    CACHE --> REPO["Ubuntu Package Repositories"]
 
    style WEB fill:#dbeafe,stroke:#2563eb,color:#111827
    style APP fill:#dcfce7,stroke:#16a34a,color:#111827
    style DB fill:#fef3c7,stroke:#d97706,color:#111827
    style CONTROL fill:#ede9fe,stroke:#7c3aed,color:#111827
Architecture Description
Users access StockFlow through the Nginx web server.
Nginx forwards application requests to the Flask application running through Gunicorn.
The Flask application communicates with the MySQL database over the private network.
Ansible automates configuration and deployment across all three tiers.
APT-Cacher-NG provides package caching through the control node, avoiding the need for a NAT Gateway.
AWS Infrastructure and Inventory
The project uses four Ubuntu EC2 instances.
InstanceRolePrivate IPInventory Groupyashu-ansibleAnsible Control Node10.0.1.20Controlyashu-webNginx Web Server10.0.1.10webserversyashu-appFlask Application Server10.0.2.10appserversyashu-databaseMySQL Database Server10.0.3.10dbservers
Inventory Groups
webservers: Nginx web server.
appservers: Flask and Gunicorn application server.
dbservers: MySQL database server.
Network and Security
HTTP traffic is accepted by the web tier.
Application traffic is restricted to the web tier.
MySQL traffic is restricted to the application server.
SSH access is restricted to authorized infrastructure.
MySQL is not exposed publicly.
Database credentials and application secrets are managed using Ansible Vault.
Ansible Roles
1. Database Role
Directory: roles/database/
Responsibilities:
Install MySQL Server.
Install Python MySQL dependencies.
Configure MySQL network binding.
Create the StockFlow production database.
Create the application database user.
Configure database privileges.
Enable and manage the MySQL service.
Authentication uses MySQL's caching_sha2_password plugin.
2. Application Server Role
Directory: roles/appserver/
Responsibilities:
Install Python and system dependencies.
Create a dedicated StockFlow Linux user.
Deploy application source code.
Create a Python virtual environment.
Install Python dependencies.
Configure production environment variables.
Initialize the production database schema.
Configure Gunicorn using systemd.
Enable and start the StockFlow application service.
3. Web Server Role
Directory: roles/webserver/
Responsibilities:
Install Nginx.
Configure the reverse proxy.
Forward incoming HTTP requests to the Gunicorn application server.
Enable and manage the Nginx service.
Technology Stack
ComponentTechnologyCloud PlatformAWSInfrastructureEC2, VPC, Security GroupsConfiguration ManagementAnsibleOperating SystemUbuntu 26.04 LTSWeb ServerNginxApplication FrameworkPython FlaskApplication ServerGunicornDatabaseMySQL 8.4Database DriverPyMySQLPackage CacheAPT-Cacher-NGVersion ControlGit and GitHub
Repository Directory Structure
ansible-three-tier/
├── ansible.cfg
├── README.md
├── .gitignore
├── inventory/
│   └── group_vars/
├── playbooks/
│   └── site.yml
├── roles/
│   ├── database/
│   ├── appserver/
│   └── webserver/
└── application/
    ├── requirements.txt
    ├── wsgi.py
    └── stockflow/
Prerequisites
AWS account.
Four Ubuntu EC2 instances.
SSH connectivity from the Ansible control node.
Python 3 and Ansible installed on the control node.
Required Ansible collections.
Ansible Vault password.
Configured AWS Security Groups and private network connectivity.
Deployment Instructions
Step 1: Clone the repository
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ansible-three-tier
Step 2: Configure Ansible
Review ansible.cfg and the inventory configuration.
Ensure the inventory contains the correct private IP addresses and SSH connection settings.
Step 3: Configure Ansible Vault
Create or configure the encrypted variables file:
ansible-vault create inventory/group_vars/all/vault.yml
Required secret variables include:
vault_stockflow_secret_key
vault_mysql_root_password
vault_mysql_password
Never commit decrypted Vault files or Vault passwords.
Step 4: Install Ansible collections
ansible-galaxy collection install community.mysql
Step 5: Verify host connectivity
ansible all -m ping --ask-vault-pass
Step 6: Validate the playbook
ansible-playbook playbooks/site.yml --syntax-check
Step 7: Execute the deployment
ansible-playbook playbooks/site.yml --ask-vault-pass
The playbook executes the deployment in the following order:
Database server configuration.
Application server deployment.
Web server configuration.
Validation and Testing
1. Ansible Connectivity
ansible all -m ping --ask-vault-pass
Expected result: All managed hosts respond successfully.
2. Database Service
ansible dbservers -b -m shell -a "systemctl is-active mysql" --ask-vault-pass
Expected result: active
3. Database Authentication Plugin
ansible dbservers -b -m shell \
  -a "mysql -NBe \"SELECT User, Host, plugin FROM mysql.user WHERE User='stockflow_user';\"" \
  --ask-vault-pass
Expected authentication plugin: caching_sha2_password.
4. Application Service
ansible appservers -b -m shell \
  -a "systemctl is-active stockflow" \
  --ask-vault-pass
Expected result: active
5. Nginx Service
ansible webservers -b -m shell \
  -a "systemctl is-active nginx" \
  --ask-vault-pass
Expected result: active
6. Application HTTP Validation
From the control node, test the web server:
curl -I http://10.0.1.10/
Expected result: An HTTP response from the StockFlow application.
7. Functional Validation
Verify the following application functionality through the web interface:
User registration.
User login and logout.
Inventory management.
Product creation and updates.
Stock movement tracking.
Order management.
Order completion.
Dashboard statistics.
Reports.
User data isolation.
Execution Playbook
The main deployment playbook is:
playbooks/site.yml
It uses the following roles:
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
Security Considerations
Application secrets are stored using Ansible Vault.
Database access is restricted to the application server.
MySQL is not exposed to the public internet.
A dedicated Linux account runs the Flask application.
Nginx acts as the public-facing web tier.
Private SSH keys and passwords are excluded from version control.
Development databases and local environment files are excluded from deployment artifacts.
Project Outcome
Successfully deployed a Flask-based retail inventory and order management application using Ansible automation on AWS.
The deployment demonstrates:
AWS three-tier architecture.
Infrastructure configuration automation.
Ansible role-based organization.
MySQL database provisioning.
Flask and Gunicorn application deployment.
Nginx reverse proxy configuration.
Secure secret management using Ansible Vault.
Package management without a NAT Gateway using APT-Cacher-NG.
Author
Project: StockFlow – AWS Three-Tier Deployment Using Ansible
Repository: https://github.com/Yashmitha-Chamala-xor/ansible-three-tier
