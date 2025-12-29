"""
Odoo Introspection Script
Discovers all available models, fields, and capabilities in the connected Odoo instance.
This helps the AI agent understand exactly what operations are possible.
"""

import xmlrpc.client
import os
import json
from dotenv import load_dotenv

load_dotenv()

# Connection details
url = os.getenv("ODOO_URL")
db = os.getenv("ODOO_DB")
username = os.getenv("ODOO_USERNAME")
password = os.getenv("ODOO_API_KEY")

# Connect
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

def execute_kw(model, method, *args, **kwargs):
    return models.execute_kw(db, uid, password, model, method, args, kwargs)

# ============================================================================
# 1. DISCOVER INSTALLED MODULES
# ============================================================================
print("=" * 80)
print("INSTALLED ODOO MODULES")
print("=" * 80)

installed_modules = execute_kw(
    'ir.module.module', 
    'search_read',
    [('state', '=', 'installed')],
    fields=['name', 'shortdesc', 'category_id'],
    order='name'
)

# Group by category
categories = {}
for mod in installed_modules:
    cat = mod['category_id'][1] if mod['category_id'] else 'Uncategorized'
    if cat not in categories:
        categories[cat] = []
    categories[cat].append(mod['name'])

for cat, mods in sorted(categories.items()):
    print(f"\n{cat}:")
    for m in sorted(mods):
        print(f"  - {m}")

# ============================================================================
# 2. KEY BUSINESS MODELS (the ones we'll use most)
# ============================================================================
print("\n" + "=" * 80)
print("KEY BUSINESS MODELS - DETAILED FIELDS")
print("=" * 80)

key_models = [
    'res.partner',        # Contacts/Customers/Vendors
    'crm.lead',           # Leads and Opportunities
    'sale.order',         # Sales Orders / Quotes
    'purchase.order',     # Purchase Orders
    'account.move',       # Invoices and Bills
    'account.move.line',  # Invoice/Bill Lines
    'stock.picking',      # Delivery/Receipt Orders
    'product.product',    # Products
    'product.template',   # Product Templates
    'ir.attachment',      # File Attachments
    'mail.message',       # Chatter Messages
    'calendar.event',     # Calendar Events
    'project.project',    # Projects
    'project.task',       # Project Tasks
    'hr.employee',        # Employees
]

model_details = {}

for model_name in key_models:
    try:
        # Get all fields for this model
        fields_info = execute_kw(model_name, 'fields_get', attributes=['string', 'type', 'required', 'readonly', 'help'])
        
        # Organize fields by type
        field_summary = {
            'required': [],
            'many2one': [],
            'one2many': [],
            'many2many': [],
            'selection': [],
            'other': []
        }
        
        for field_name, field_data in fields_info.items():
            field_type = field_data.get('type', 'unknown')
            is_required = field_data.get('required', False)
            label = field_data.get('string', field_name)
            
            entry = f"{field_name} ({label})"
            
            if is_required:
                field_summary['required'].append(entry)
            elif field_type == 'many2one':
                field_summary['many2one'].append(entry)
            elif field_type == 'one2many':
                field_summary['one2many'].append(entry)
            elif field_type == 'many2many':
                field_summary['many2many'].append(entry)
            elif field_type == 'selection':
                # Include selection options
                options = field_data.get('selection', [])
                if options:
                    entry += f" → {options}"
                field_summary['selection'].append(entry)
        
        model_details[model_name] = {
            'total_fields': len(fields_info),
            'summary': field_summary
        }
        
        print(f"\n### {model_name} ({len(fields_info)} fields) ###")
        
        if field_summary['required']:
            print("  REQUIRED FIELDS:")
            for f in sorted(field_summary['required'])[:10]:
                print(f"    - {f}")
        
        if field_summary['selection']:
            print("  KEY SELECTION FIELDS:")
            for f in sorted(field_summary['selection'])[:5]:
                print(f"    - {f}")
                
    except Exception as e:
        print(f"\n### {model_name} - ERROR: {e}")

# ============================================================================
# 3. PURCHASE ORDER SPECIFIC DETAILS
# ============================================================================
print("\n" + "=" * 80)
print("PURCHASE ORDER (purchase.order) - FULL FIELD LIST")
print("=" * 80)

po_fields = execute_kw('purchase.order', 'fields_get', attributes=['string', 'type', 'required', 'help'])
for field_name, field_data in sorted(po_fields.items()):
    print(f"  {field_name}: {field_data.get('type')} - {field_data.get('string')}")

# ============================================================================
# 4. ACCOUNT.MOVE (INVOICES/BILLS) - CRITICAL FOR BILLING
# ============================================================================
print("\n" + "=" * 80)
print("ACCOUNT.MOVE (Invoices/Bills) - MOVE TYPES")
print("=" * 80)

move_fields = execute_kw('account.move', 'fields_get', ['move_type'], attributes=['selection'])
if 'move_type' in move_fields:
    print("move_type options:")
    for option in move_fields.get('move_type', {}).get('selection', []):
        print(f"  - {option[0]}: {option[1]}")

# ============================================================================
# 5. IR.ATTACHMENT - HOW TO UPLOAD FILES
# ============================================================================
print("\n" + "=" * 80)
print("IR.ATTACHMENT - FILE UPLOAD FIELDS")
print("=" * 80)

attach_fields = execute_kw('ir.attachment', 'fields_get', attributes=['string', 'type', 'required', 'help'])
important_attach_fields = ['name', 'datas', 'res_model', 'res_id', 'mimetype', 'type', 'description']
for field_name in important_attach_fields:
    if field_name in attach_fields:
        fd = attach_fields[field_name]
        print(f"  {field_name}: {fd.get('type')} - {fd.get('string')}")
        if fd.get('help'):
            print(f"      Help: {fd.get('help')}")

# ============================================================================
# 6. SAMPLE: GET RECENT PURCHASE ORDERS WITH ALL DETAILS
# ============================================================================
print("\n" + "=" * 80)
print("SAMPLE: RECENT PURCHASE ORDERS")
print("=" * 80)

recent_pos = execute_kw(
    'purchase.order',
    'search_read',
    [],
    fields=['name', 'partner_id', 'amount_total', 'state', 'date_order', 'invoice_status', 'order_line'],
    limit=3,
    order='date_order desc'
)

for po in recent_pos:
    print(f"\n{po['name']}:")
    print(f"  Vendor: {po['partner_id'][1] if po['partner_id'] else 'N/A'}")
    print(f"  Total: ${po['amount_total']:,.2f}")
    print(f"  State: {po['state']}")
    print(f"  Invoice Status: {po.get('invoice_status', 'N/A')}")
    print(f"  Order Lines: {len(po.get('order_line', []))} items")

# ============================================================================
# 7. CRM PIPELINE STAGES
# ============================================================================
print("\n" + "=" * 80)
print("CRM PIPELINE STAGES")
print("=" * 80)

try:
    stages = execute_kw(
        'crm.stage',
        'search_read',
        [],
        fields=['name', 'sequence', 'is_won'],
        order='sequence'
    )
    for stage in stages:
        won = " (WON)" if stage.get('is_won') else ""
        print(f"  {stage['sequence']}. {stage['name']}{won}")
except:
    print("  CRM module may not be installed or accessible")

# ============================================================================
# 8. AVAILABLE METHODS ON PURCHASE ORDER
# ============================================================================
print("\n" + "=" * 80)
print("AVAILABLE METHODS ON purchase.order")
print("=" * 80)

# Standard CRUD methods available on all models
print("Standard Methods (available on all models):")
print("  - search(domain) -> returns list of IDs")
print("  - search_read(domain, fields, limit, order) -> returns list of dicts")
print("  - read(ids, fields) -> returns list of dicts")
print("  - create(vals) -> returns new record ID")
print("  - write(ids, vals) -> updates records, returns True")
print("  - unlink(ids) -> deletes records, returns True")
print("  - fields_get() -> returns field definitions")
print("  - name_get(ids) -> returns [(id, name), ...]")

# Business methods specific to purchase.order
print("\nBusiness Methods (purchase.order specific):")
print("  - button_confirm() → Confirm PO (RFQ → Purchase Order)")
print("  - button_cancel() → Cancel PO")
print("  - button_draft() → Set back to Draft")
print("  - action_create_invoice() → Create Vendor Bill from PO")

print("\n" + "=" * 80)
print("INTROSPECTION COMPLETE")
print("=" * 80)

