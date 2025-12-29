# Odoo-Cursor Integration - Full Edition

A comprehensive, **self-improving** integration between Cursor AI and Odoo ERP. This package enables AI-powered automation of your business operations with automatic documentation updates.

---

## 🚀 Quick Start (3 Minutes)

### Windows Users: Double-click `SETUP.bat`

### Or run manually:
```powershell
python SETUP.py
```

The setup wizard will:
1. ✅ Ask for your Odoo credentials
2. ✅ Test your connection
3. ✅ Show your configuration (stages, tags, teams)
4. ✅ Guide you through next steps

**That's it!** See `QUICK_START.md` for a one-page guide.

---

## What's Included

```
odoo-cursor-integration/
├── .cursor/rules/                    # AI behavior rules for Odoo operations
│   ├── odoo/                         # Module-specific documentation (11 files)
│   │   ├── odoo-index.mdc            # Master index
│   │   ├── odoo-core.mdc             # CRUD, domains, attachments
│   │   ├── odoo-crm.mdc              # Leads, opportunities, pipeline
│   │   ├── odoo-accounting.mdc       # Invoices, bills, journals
│   │   ├── odoo-hr.mdc               # Employees, departments, time off
│   │   ├── odoo-inventory.mdc        # Stock, warehouses, products
│   │   ├── odoo-marketing.mdc        # Email, social, campaigns
│   │   ├── odoo-project.mdc          # Projects, tasks, helpdesk
│   │   ├── odoo-purchase.mdc         # POs, RFQs, vendor bills
│   │   ├── odoo-sales.mdc            # Quotations, orders, subscriptions
│   │   └── odoo-website.mdc          # Blog, forum, eLearning
│   └── tools/
│       ├── odoo-integration.mdc      # Complete operations manual (44KB)
│       └── odoo-knowledge.mdc        # Knowledge base management
├── tools-and-utilities/              # Python scripts (6 files)
│   ├── odoo_client.py                # Full API client library (49KB)
│   ├── odoo_cli.py                   # CLI for quick operations
│   ├── odoo_master_discovery.py      # Comprehensive config discovery
│   ├── odoo_full_discovery.py        # System introspection
│   ├── odoo_gap_analysis.py          # Module analysis
│   └── odoo_introspect.py            # Field/model exploration
├── .env.template                     # Configuration template
├── README.md                         # This file
└── BUNDLE.ps1                        # Re-bundle script
```

---

## ⚡ Self-Improving Documentation System

This integration automatically improves itself over time. The AI agent will:

### 1. Update Configuration Data When It Changes
- Pipeline stages added/renamed → Updates `odoo-crm.mdc`
- New CRM tags created → Updates `odoo-crm.mdc`
- New journals/payment terms → Updates `odoo-accounting.mdc`
- New departments/jobs → Updates `odoo-hr.mdc`
- Any new configuration IDs

### 2. Document Trial-and-Error Learnings
- API behavior discovered through debugging
- Error fixes (encoding, escaping, etc.)
- Workarounds for Odoo quirks
- New patterns or techniques

### 3. Expand CLI Capabilities
When you ask for an operation the CLI can't do, it adds the capability automatically.

**This happens WITHOUT prompting - the agent does it automatically.**

---

## Quick Start

### Step 1: Configure Your Credentials

1. Copy `.env.template` to `.env`:
   ```powershell
   Copy-Item .env.template .env
   ```

2. Edit `.env` with your Odoo credentials:
   - **ODOO_URL**: Your Odoo instance URL (e.g., `https://mycompany.odoo.com`)
   - **ODOO_DB**: Database name
   - **ODOO_USERNAME**: Your Odoo login email
   - **ODOO_API_KEY**: Generate from Odoo (see below)

### Step 2: Generate an Odoo API Key

1. Log into your Odoo instance
2. Go to **Settings** > **Users & Companies** > **Users**
3. Click your user profile
4. Click **Action** (gear icon) > **API Keys**
5. Click **New API Key**
6. Give it a name (e.g., "Cursor Integration")
7. Copy the generated key to your `.env` file

### Step 3: Install Cursor Rules

Copy the `.cursor` folder to your project root:

```powershell
Copy-Item -Recurse ".cursor" "C:\path\to\your\project\"
```

Or merge with existing rules:

```powershell
Copy-Item -Recurse ".cursor\rules\odoo" "C:\path\to\your\project\.cursor\rules\"
Copy-Item ".cursor\rules\tools\odoo*.mdc" "C:\path\to\your\project\.cursor\rules\tools\"
```

### Step 4: Install Python Tools

```powershell
Copy-Item -Recurse "tools-and-utilities" "C:\path\to\your\project\"
pip install python-dotenv
```

### Step 5: Run Configuration Discovery

This captures YOUR organization's specific IDs (stages, tags, teams, etc.):

```powershell
python tools-and-utilities/odoo_master_discovery.py
```

The output shows all your CRM stages, tags, teams, departments, etc. Update the MDC files with your IDs.

### Step 6: Test Your Connection

```powershell
python tools-and-utilities/odoo_client.py
```

You should see your recent POs, leads, and other data.

---

## Using the CLI

Quick operations without writing scripts:

```bash
# CRM Operations
python odoo_cli.py pipeline                           # Show all stages
python odoo_cli.py lead --name "New Opp" --contact "John" --email "j@ex.com"
python odoo_cli.py lead --id 123                      # View lead details
python odoo_cli.py lead --id 123 --stage "Qualification"
python odoo_cli.py leads --search "golf"              # Search leads

# Contact Operations
python odoo_cli.py contacts --search "smith"          # Search contacts
```

---

## Using the Python Client

```python
from odoo_client import OdooClient

client = OdooClient()
client.connect()

# CRM
lead_id = client.create_lead(
    name="New Opportunity",
    contact_name="John Smith",
    email="john@example.com",
    expected_revenue=45000
)

# Move lead to stage
client.move_lead_to_stage(lead_id, stage_id=5)

# Purchase Orders
pos = client.get_purchase_orders(limit=5)

# Create vendor bill from PO (40% deposit)
client.create_vendor_bill_from_po(po_id, amount_percent=0.4)

# File Attachments
client.attach_file_to_record('crm.lead', lead_id, '/path/to/file.pdf')

# Calendar
client.create_calendar_event(
    name="Discovery Call",
    start="2025-01-15 14:00:00",
    duration_hours=0.5,
    partner_ids=[contact_id]
)

# Knowledge Base
client.create_knowledge_article(
    name="How to do X",
    body="<p>Instructions here...</p>",
    parent_id=client.KNOWLEDGE_IDS['SOPS']
)

# Helpdesk
client.create_helpdesk_ticket(
    name="Customer issue",
    partner_id=customer_id,
    team_id=8
)
```

---

## Discovery Scripts

### Master Discovery (Recommended)
```powershell
python tools-and-utilities/odoo_master_discovery.py
```
Captures everything: stages, tags, teams, journals, departments, warehouses, products, and more.

### Gap Analysis
```powershell
python tools-and-utilities/odoo_gap_analysis.py
```
Shows which Odoo modules are installed vs not installed.

### Field Introspection
```powershell
python tools-and-utilities/odoo_introspect.py
```
Explore fields and methods on any model.

---

## API Access Levels

**Your API key permissions determine what you can access.** If you get "Access Denied" errors:

1. Check your user has access to the model (e.g., Accounting requires specific permissions)
2. Check multi-company access if applicable
3. Some operations require admin rights

The client handles most errors gracefully and will tell you what went wrong.

---

## Customizing for Your Organization

### After Running Discovery

Update these files with YOUR specific IDs:

| What Changed | Update This File |
|--------------|------------------|
| CRM stages, tags, teams | `odoo-crm.mdc` |
| Journals, payment terms | `odoo-accounting.mdc` |
| Departments, job positions | `odoo-hr.mdc` |
| Warehouses, locations | `odoo-inventory.mdc` |
| Project stages, tags | `odoo-project.mdc` |
| Helpdesk teams | `odoo-project.mdc` |
| Mailing lists | `odoo-marketing.mdc` |
| Blogs | `odoo-website.mdc` |

### Adding Custom Methods

Edit `odoo_client.py` to add your own methods:

```python
def my_custom_workflow(self, ...):
    """Your custom business logic here."""
    # Use self.search_read, self.create, self.write, etc.
    pass
```

---

## Troubleshooting

### "Access Denied" Error
- Check your API key is valid
- Verify permissions on your user
- Some models require specific group access

### "Database not found"
- Check ODOO_DB matches exactly (case-sensitive)

### Unicode Errors on Windows
The scripts include UTF-8 handling. If you still get errors:
```powershell
$env:PYTHONIOENCODING = "utf-8"
```

### Module Not Found
- Some methods require specific Odoo modules to be installed
- Run `odoo_gap_analysis.py` to see what's installed

---

## File Reference

### Python Tools

| File | Size | Purpose |
|------|------|---------|
| `odoo_client.py` | 49 KB | Full API client with 50+ methods |
| `odoo_cli.py` | 8 KB | Command-line interface |
| `odoo_master_discovery.py` | 27 KB | Comprehensive config discovery |
| `odoo_full_discovery.py` | 22 KB | System introspection |
| `odoo_gap_analysis.py` | 24 KB | Module installation analysis |
| `odoo_introspect.py` | 9 KB | Field/model exploration |

### MDC Documentation

| File | Size | Coverage |
|------|------|----------|
| `odoo-integration.mdc` | 44 KB | Complete operations manual |
| `odoo-knowledge.mdc` | 10 KB | Knowledge base management |
| `odoo-crm.mdc` | 7 KB | Leads, opportunities, pipeline |
| `odoo-purchase.mdc` | 7 KB | POs, RFQs, vendor bills |
| `odoo-accounting.mdc` | 7 KB | Invoices, bills, journals |
| `odoo-inventory.mdc` | 7 KB | Stock, warehouses, products |
| `odoo-marketing.mdc` | 7 KB | Email, social, campaigns |
| `odoo-website.mdc` | 9 KB | Blog, forum, eLearning |
| `odoo-core.mdc` | 6 KB | CRUD, domains, attachments |
| `odoo-hr.mdc` | 6 KB | Employees, time off |
| `odoo-project.mdc` | 6 KB | Tasks, helpdesk, FSM |
| `odoo-sales.mdc` | 6 KB | Quotations, orders |
| `odoo-index.mdc` | 6 KB | Master index |

---

## Self-Improvement Triggers

The AI agent will automatically update documentation when:

1. **API returns an ID not in docs** → Updates config data
2. **Solves an error through debugging** → Documents the fix
3. **Discovers internal behavior** → Documents the pattern
4. **Creates a reusable script** → Saves it and documents usage

**To force a full refresh:**
```powershell
python tools-and-utilities/odoo_master_discovery.py
```

---

## Re-Bundling

After making improvements, create a new zip:

```powershell
.\BUNDLE.ps1
# or from parent folder:
..\CREATE_ZIP.ps1
```

---

## License

Internal use only. Do not distribute outside the organization.
