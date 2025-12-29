"""
ODOO FULL CAPABILITY DISCOVERY
==============================
This script discovers EVERYTHING the Odoo API can do.
It will output a comprehensive map of all models, fields, methods, and capabilities.
"""

import xmlrpc.client
import os
import json
from dotenv import load_dotenv

load_dotenv()

# Connection
url = os.getenv("ODOO_URL")
db = os.getenv("ODOO_DB")
username = os.getenv("ODOO_USERNAME")
password = os.getenv("ODOO_API_KEY")

common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

def execute_kw(model, method, *args, **kwargs):
    return models.execute_kw(db, uid, password, model, method, list(args), kwargs)

def safe_print(text):
    """Print with encoding safety for Windows"""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', 'replace').decode('ascii'))

# ============================================================================
# 1. DISCOVER ALL ACCESSIBLE MODELS
# ============================================================================
safe_print("=" * 100)
safe_print("PHASE 1: DISCOVERING ALL ACCESSIBLE MODELS")
safe_print("=" * 100)

# Get all models from ir.model
all_models = execute_kw('ir.model', 'search_read', [], 
                        fields=['model', 'name', 'state', 'transient'],
                        order='model')

safe_print(f"\nTotal models in system: {len(all_models)}")

# Categorize models
categories = {
    'CRM': [],
    'Sales': [],
    'Purchase': [],
    'Accounting': [],
    'Inventory': [],
    'HR': [],
    'Project': [],
    'Helpdesk': [],
    'Calendar': [],
    'Documents': [],
    'Website': [],
    'Marketing': [],
    'Other': []
}

for m in all_models:
    model_name = m['model']
    if model_name.startswith('crm.'):
        categories['CRM'].append(model_name)
    elif model_name.startswith('sale.'):
        categories['Sales'].append(model_name)
    elif model_name.startswith('purchase.'):
        categories['Purchase'].append(model_name)
    elif model_name.startswith('account.'):
        categories['Accounting'].append(model_name)
    elif model_name.startswith('stock.'):
        categories['Inventory'].append(model_name)
    elif model_name.startswith('hr.') or model_name.startswith('hr_'):
        categories['HR'].append(model_name)
    elif model_name.startswith('project.'):
        categories['Project'].append(model_name)
    elif model_name.startswith('helpdesk.'):
        categories['Helpdesk'].append(model_name)
    elif model_name.startswith('calendar.'):
        categories['Calendar'].append(model_name)
    elif model_name.startswith('documents.'):
        categories['Documents'].append(model_name)
    elif model_name.startswith('website'):
        categories['Website'].append(model_name)
    elif model_name.startswith('marketing') or model_name.startswith('mass_mailing'):
        categories['Marketing'].append(model_name)

for cat, model_list in categories.items():
    if model_list:
        safe_print(f"\n{cat} ({len(model_list)} models):")
        for m in sorted(model_list)[:20]:  # Show first 20
            safe_print(f"  - {m}")
        if len(model_list) > 20:
            safe_print(f"  ... and {len(model_list) - 20} more")

# ============================================================================
# 2. CRM DEEP DIVE - Tags, Stages, Teams, etc.
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 2: CRM COMPLETE STRUCTURE")
safe_print("=" * 100)

# CRM Tags
safe_print("\n--- CRM TAGS (crm.tag) ---")
try:
    tags = execute_kw('crm.tag', 'search_read', [], fields=['name', 'color'])
    safe_print(f"Total tags: {len(tags)}")
    for tag in tags:
        safe_print(f"  - ID {tag['id']}: {tag['name']} (color: {tag.get('color', 'none')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# CRM Stages
safe_print("\n--- CRM STAGES (crm.stage) ---")
try:
    stages = execute_kw('crm.stage', 'search_read', [], 
                        fields=['name', 'sequence', 'is_won', 'fold', 'requirements', 'team_id'])
    for stage in stages:
        won = " [WON]" if stage.get('is_won') else ""
        fold = " [FOLDED]" if stage.get('fold') else ""
        safe_print(f"  - ID {stage['id']}: {stage['name']}{won}{fold} (seq: {stage['sequence']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# CRM Teams
safe_print("\n--- SALES TEAMS (crm.team) ---")
try:
    teams = execute_kw('crm.team', 'search_read', [], 
                       fields=['name', 'active', 'user_id', 'member_ids', 'use_leads', 'use_opportunities'])
    for team in teams:
        safe_print(f"  - ID {team['id']}: {team['name']}")
        safe_print(f"      Leader: {team.get('user_id', 'None')}")
        safe_print(f"      Uses Leads: {team.get('use_leads', False)}, Uses Opportunities: {team.get('use_opportunities', False)}")
except Exception as e:
    safe_print(f"  Error: {e}")

# CRM Lost Reasons
safe_print("\n--- LOST REASONS (crm.lost.reason) ---")
try:
    lost_reasons = execute_kw('crm.lost.reason', 'search_read', [], fields=['name'])
    for lr in lost_reasons:
        safe_print(f"  - ID {lr['id']}: {lr['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Lead Sources (UTM)
safe_print("\n--- UTM SOURCES (utm.source) ---")
try:
    sources = execute_kw('utm.source', 'search_read', [], fields=['name'])
    for s in sources[:15]:
        safe_print(f"  - ID {s['id']}: {s['name']}")
    if len(sources) > 15:
        safe_print(f"  ... and {len(sources) - 15} more")
except Exception as e:
    safe_print(f"  Error: {e}")

# UTM Campaigns
safe_print("\n--- UTM CAMPAIGNS (utm.campaign) ---")
try:
    campaigns = execute_kw('utm.campaign', 'search_read', [], fields=['name', 'stage_id'])
    for c in campaigns[:10]:
        safe_print(f"  - ID {c['id']}: {c['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# UTM Medium
safe_print("\n--- UTM MEDIUMS (utm.medium) ---")
try:
    mediums = execute_kw('utm.medium', 'search_read', [], fields=['name'])
    for m in mediums:
        safe_print(f"  - ID {m['id']}: {m['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 3. ACCOUNTING DEEP DIVE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 3: ACCOUNTING COMPLETE STRUCTURE")
safe_print("=" * 100)

# Journals
safe_print("\n--- JOURNALS (account.journal) ---")
try:
    journals = execute_kw('account.journal', 'search_read', [], 
                          fields=['name', 'type', 'code', 'default_account_id'])
    for j in journals:
        safe_print(f"  - ID {j['id']}: {j['name']} ({j['code']}) - Type: {j['type']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Payment Terms
safe_print("\n--- PAYMENT TERMS (account.payment.term) ---")
try:
    terms = execute_kw('account.payment.term', 'search_read', [], fields=['name', 'note'])
    for t in terms:
        safe_print(f"  - ID {t['id']}: {t['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Tax Types
safe_print("\n--- TAXES (account.tax) ---")
try:
    taxes = execute_kw('account.tax', 'search_read', [], 
                       fields=['name', 'type_tax_use', 'amount', 'amount_type'])
    for tax in taxes[:15]:
        safe_print(f"  - ID {tax['id']}: {tax['name']} ({tax['amount']}% - {tax['type_tax_use']})")
    if len(taxes) > 15:
        safe_print(f"  ... and {len(taxes) - 15} more")
except Exception as e:
    safe_print(f"  Error: {e}")

# Fiscal Positions
safe_print("\n--- FISCAL POSITIONS (account.fiscal.position) ---")
try:
    fps = execute_kw('account.fiscal.position', 'search_read', [], fields=['name', 'auto_apply'])
    for fp in fps:
        safe_print(f"  - ID {fp['id']}: {fp['name']} (Auto-apply: {fp.get('auto_apply', False)})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 4. PRODUCT CATEGORIES & ATTRIBUTES
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 4: PRODUCTS COMPLETE STRUCTURE")
safe_print("=" * 100)

# Product Categories
safe_print("\n--- PRODUCT CATEGORIES (product.category) ---")
try:
    cats = execute_kw('product.category', 'search_read', [], 
                      fields=['name', 'parent_id', 'complete_name'])
    for cat in cats:
        safe_print(f"  - ID {cat['id']}: {cat.get('complete_name', cat['name'])}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Product Attributes
safe_print("\n--- PRODUCT ATTRIBUTES (product.attribute) ---")
try:
    attrs = execute_kw('product.attribute', 'search_read', [], 
                       fields=['name', 'create_variant', 'display_type'])
    for attr in attrs:
        safe_print(f"  - ID {attr['id']}: {attr['name']} (Variant: {attr.get('create_variant', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Units of Measure
safe_print("\n--- UNITS OF MEASURE (uom.uom) ---")
try:
    uoms = execute_kw('uom.uom', 'search_read', [], fields=['name', 'category_id', 'uom_type'])
    for uom in uoms:
        safe_print(f"  - ID {uom['id']}: {uom['name']} ({uom.get('uom_type', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 5. INVENTORY STRUCTURE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 5: INVENTORY COMPLETE STRUCTURE")
safe_print("=" * 100)

# Warehouses
safe_print("\n--- WAREHOUSES (stock.warehouse) ---")
try:
    warehouses = execute_kw('stock.warehouse', 'search_read', [], 
                            fields=['name', 'code', 'partner_id', 'lot_stock_id'])
    for wh in warehouses:
        safe_print(f"  - ID {wh['id']}: {wh['name']} ({wh['code']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Locations
safe_print("\n--- STOCK LOCATIONS (stock.location) ---")
try:
    locations = execute_kw('stock.location', 'search_read', 
                           [('usage', 'in', ['internal', 'transit', 'supplier', 'customer', 'inventory'])],
                           fields=['name', 'complete_name', 'usage'])
    for loc in locations[:15]:
        safe_print(f"  - ID {loc['id']}: {loc.get('complete_name', loc['name'])} ({loc['usage']})")
    if len(locations) > 15:
        safe_print(f"  ... and {len(locations) - 15} more")
except Exception as e:
    safe_print(f"  Error: {e}")

# Picking Types (Operation Types)
safe_print("\n--- OPERATION TYPES (stock.picking.type) ---")
try:
    picking_types = execute_kw('stock.picking.type', 'search_read', [],
                               fields=['name', 'code', 'sequence_code', 'warehouse_id'])
    for pt in picking_types:
        safe_print(f"  - ID {pt['id']}: {pt['name']} ({pt['code']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 6. HR STRUCTURE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 6: HR COMPLETE STRUCTURE")
safe_print("=" * 100)

# Departments
safe_print("\n--- DEPARTMENTS (hr.department) ---")
try:
    depts = execute_kw('hr.department', 'search_read', [], 
                       fields=['name', 'manager_id', 'parent_id', 'member_ids'])
    for d in depts:
        manager = d['manager_id'][1] if d.get('manager_id') else "No Manager"
        safe_print(f"  - ID {d['id']}: {d['name']} (Manager: {manager})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Job Positions
safe_print("\n--- JOB POSITIONS (hr.job) ---")
try:
    jobs = execute_kw('hr.job', 'search_read', [], 
                      fields=['name', 'department_id', 'no_of_employee', 'expected_employees'])
    for j in jobs:
        safe_print(f"  - ID {j['id']}: {j['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Employee Categories (Tags)
safe_print("\n--- EMPLOYEE CATEGORIES/TAGS (hr.employee.category) ---")
try:
    emp_cats = execute_kw('hr.employee.category', 'search_read', [], fields=['name', 'color'])
    for ec in emp_cats:
        safe_print(f"  - ID {ec['id']}: {ec['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 7. PROJECT STRUCTURE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 7: PROJECT COMPLETE STRUCTURE")
safe_print("=" * 100)

# Project Tags
safe_print("\n--- PROJECT TAGS (project.tags) ---")
try:
    proj_tags = execute_kw('project.tags', 'search_read', [], fields=['name', 'color'])
    for pt in proj_tags:
        safe_print(f"  - ID {pt['id']}: {pt['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Task Stages
safe_print("\n--- TASK STAGES (project.task.type) ---")
try:
    task_stages = execute_kw('project.task.type', 'search_read', [], 
                             fields=['name', 'sequence', 'fold', 'project_ids'])
    for ts in task_stages:
        safe_print(f"  - ID {ts['id']}: {ts['name']} (seq: {ts['sequence']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 8. KEY MODEL METHODS DISCOVERY
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 8: DISCOVERING AVAILABLE METHODS ON KEY MODELS")
safe_print("=" * 100)

# For each key model, try to discover what business methods are available
key_models_to_inspect = [
    'crm.lead',
    'sale.order',
    'purchase.order',
    'account.move',
    'res.partner',
    'product.product',
    'stock.picking',
    'project.task',
    'calendar.event',
]

# Common business methods to test
common_methods = [
    # CRM Lead methods
    'action_set_won', 'action_set_lost', 'action_set_won_rainbowman',
    '_convert_opportunity_data', 'convert_opportunity',
    # Sales/Purchase methods
    'action_confirm', 'action_cancel', 'action_draft',
    'button_confirm', 'button_cancel', 'button_draft',
    # Invoice/Bill methods
    'action_post', 'button_draft', 'action_invoice_register_payment',
    # Stock methods
    'action_confirm', 'action_assign', 'button_validate',
    # General
    'message_post', 'activity_schedule', 'action_archive', 'action_unarchive',
]

for model in key_models_to_inspect:
    safe_print(f"\n--- {model} ---")
    try:
        # Get model info
        model_info = execute_kw('ir.model', 'search_read', 
                                [('model', '=', model)],
                                fields=['name', 'state'])
        if model_info:
            safe_print(f"  Display Name: {model_info[0]['name']}")
        
        # Get fields to understand the model
        fields = execute_kw(model, 'fields_get', attributes=['string', 'type', 'required'])
        
        # Count field types
        field_types = {}
        required_fields = []
        for fname, fdata in fields.items():
            ftype = fdata.get('type', 'unknown')
            field_types[ftype] = field_types.get(ftype, 0) + 1
            if fdata.get('required'):
                required_fields.append(fname)
        
        safe_print(f"  Total Fields: {len(fields)}")
        safe_print(f"  Field Types: {dict(sorted(field_types.items(), key=lambda x: -x[1])[:5])}")
        safe_print(f"  Required: {required_fields[:8]}{'...' if len(required_fields) > 8 else ''}")
        
    except Exception as e:
        safe_print(f"  Error: {e}")

# ============================================================================
# 9. PARTNER (CONTACT) CATEGORIES/TAGS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 9: CONTACT CATEGORIES & TAGS")
safe_print("=" * 100)

# Partner Categories (Tags)
safe_print("\n--- PARTNER CATEGORIES/TAGS (res.partner.category) ---")
try:
    partner_cats = execute_kw('res.partner.category', 'search_read', [], 
                              fields=['name', 'color', 'parent_id', 'active'])
    for pc in partner_cats:
        safe_print(f"  - ID {pc['id']}: {pc['name']} (color: {pc.get('color', 0)})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Partner Titles
safe_print("\n--- PARTNER TITLES (res.partner.title) ---")
try:
    titles = execute_kw('res.partner.title', 'search_read', [], fields=['name', 'shortcut'])
    for t in titles:
        safe_print(f"  - ID {t['id']}: {t['name']} ({t.get('shortcut', '')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Industries
safe_print("\n--- INDUSTRIES (res.partner.industry) ---")
try:
    industries = execute_kw('res.partner.industry', 'search_read', [], fields=['name', 'full_name'])
    for ind in industries[:15]:
        safe_print(f"  - ID {ind['id']}: {ind.get('full_name', ind['name'])}")
    if len(industries) > 15:
        safe_print(f"  ... and {len(industries) - 15} more")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 10. ACTIVITY TYPES (for scheduling activities)
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 10: ACTIVITY TYPES & SCHEDULING")
safe_print("=" * 100)

safe_print("\n--- ACTIVITY TYPES (mail.activity.type) ---")
try:
    activity_types = execute_kw('mail.activity.type', 'search_read', [],
                                fields=['name', 'category', 'delay_count', 'delay_unit', 
                                        'delay_from', 'icon', 'default_user_id'])
    for at in activity_types:
        delay = f"{at.get('delay_count', 0)} {at.get('delay_unit', 'days')}"
        safe_print(f"  - ID {at['id']}: {at['name']} (delay: {delay})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 11. COUNTRIES, STATES, CURRENCIES
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 11: REFERENCE DATA")
safe_print("=" * 100)

# Countries (just count)
safe_print("\n--- COUNTRIES (res.country) ---")
try:
    countries = execute_kw('res.country', 'search_read', [], fields=['name', 'code'])
    safe_print(f"  Total countries: {len(countries)}")
    # Show US
    us = [c for c in countries if c['code'] == 'US']
    if us:
        safe_print(f"  USA ID: {us[0]['id']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# US States
safe_print("\n--- US STATES (res.country.state) ---")
try:
    us_states = execute_kw('res.country.state', 'search_read', 
                           [('country_id.code', '=', 'US')],
                           fields=['name', 'code'])
    safe_print(f"  Total US states: {len(us_states)}")
    tn = [s for s in us_states if s['code'] == 'TN']
    if tn:
        safe_print(f"  Tennessee ID: {tn[0]['id']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Currencies
safe_print("\n--- ACTIVE CURRENCIES (res.currency) ---")
try:
    currencies = execute_kw('res.currency', 'search_read', 
                            [('active', '=', True)],
                            fields=['name', 'symbol', 'rate'])
    for curr in currencies:
        safe_print(f"  - ID {curr['id']}: {curr['name']} ({curr['symbol']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 12. USERS & ACCESS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 12: USERS")
safe_print("=" * 100)

safe_print("\n--- USERS (res.users) ---")
try:
    users = execute_kw('res.users', 'search_read', 
                       [('active', '=', True)],
                       fields=['name', 'login', 'partner_id'])
    for u in users:
        safe_print(f"  - ID {u['id']}: {u['name']} ({u['login']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 13. COMPANIES
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PHASE 13: COMPANIES")
safe_print("=" * 100)

safe_print("\n--- COMPANIES (res.company) ---")
try:
    companies = execute_kw('res.company', 'search_read', [],
                           fields=['name', 'partner_id', 'currency_id', 'email', 'phone'])
    for c in companies:
        safe_print(f"  - ID {c['id']}: {c['name']}")
        safe_print(f"      Email: {c.get('email', 'N/A')}, Phone: {c.get('phone', 'N/A')}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("DISCOVERY COMPLETE")
safe_print("=" * 100)
safe_print("\nThis discovery script has mapped out the key structures in your Odoo instance.")
safe_print("Use this information to build comprehensive automation rules.")







