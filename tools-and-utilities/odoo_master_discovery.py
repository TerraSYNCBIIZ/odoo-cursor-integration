"""
Odoo Master Discovery Script
=============================
This script performs a COMPLETE discovery of all available Odoo modules, models, and capabilities.

Based on the official Odoo app catalog (https://www.odoo.com/page/all-apps), this script:
1. Discovers ALL installed models via ir.model
2. Maps models to their parent apps/modules
3. Gets field definitions for key models
4. Retrieves configuration data (stages, tags, types, etc.)
5. Generates comprehensive documentation

Run this to get a complete picture of what's available in your Odoo instance.

Author: AI Agent for TerraSync
Version: 1.0.0
"""

import xmlrpc.client
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from collections import defaultdict

load_dotenv()

# =============================================================================
# OFFICIAL ODOO APP CATALOG (from odoo.com/page/all-apps)
# This is the complete list of apps we need to check for
# =============================================================================

ODOO_APP_CATALOG = {
    # FINANCE
    "Accounting": {
        "technical_name": "account",
        "primary_models": ["account.move", "account.journal", "account.account", "account.tax", "account.payment"],
        "description": "Full accounting, invoicing, bank reconciliation"
    },
    "Invoicing": {
        "technical_name": "account",
        "primary_models": ["account.move", "account.payment"],
        "description": "Customer invoicing (subset of Accounting)"
    },
    "Expenses": {
        "technical_name": "hr_expense",
        "primary_models": ["hr.expense", "hr.expense.sheet"],
        "description": "Employee expense management"
    },
    "Spreadsheet (BI)": {
        "technical_name": "spreadsheet",
        "primary_models": ["spreadsheet.dashboard", "spreadsheet.template"],
        "description": "Business intelligence spreadsheets"
    },
    "Documents": {
        "technical_name": "documents",
        "primary_models": ["documents.document", "documents.folder", "documents.tag"],
        "description": "Document management system"
    },
    "Sign": {
        "technical_name": "sign",
        "primary_models": ["sign.template", "sign.request", "sign.request.item"],
        "description": "Electronic signatures"
    },
    
    # SALES
    "CRM": {
        "technical_name": "crm",
        "primary_models": ["crm.lead", "crm.stage", "crm.tag", "crm.team", "crm.lost.reason"],
        "description": "Customer relationship management, pipeline"
    },
    "Sales": {
        "technical_name": "sale",
        "primary_models": ["sale.order", "sale.order.line", "sale.order.template"],
        "description": "Sales orders and quotations"
    },
    "POS Shop": {
        "technical_name": "point_of_sale",
        "primary_models": ["pos.config", "pos.session", "pos.order", "pos.payment.method"],
        "description": "Point of Sale for retail"
    },
    "POS Restaurant": {
        "technical_name": "pos_restaurant",
        "primary_models": ["restaurant.floor", "restaurant.table"],
        "description": "POS extension for restaurants"
    },
    "Subscriptions": {
        "technical_name": "sale_subscription",
        "primary_models": ["sale.subscription", "sale.subscription.plan", "sale.subscription.stage"],
        "description": "Recurring billing and subscriptions"
    },
    "Rental": {
        "technical_name": "sale_renting",
        "primary_models": ["sale.order"],  # Uses sale.order with rental fields
        "description": "Equipment and product rentals"
    },
    
    # WEBSITE
    "Website Builder": {
        "technical_name": "website",
        "primary_models": ["website", "website.page", "website.menu"],
        "description": "Website and page builder"
    },
    "eCommerce": {
        "technical_name": "website_sale",
        "primary_models": ["product.template", "sale.order"],
        "description": "Online store"
    },
    "Blog": {
        "technical_name": "website_blog",
        "primary_models": ["blog.blog", "blog.post", "blog.tag"],
        "description": "Blogging platform"
    },
    "Forum": {
        "technical_name": "website_forum",
        "primary_models": ["forum.forum", "forum.post", "forum.tag"],
        "description": "Community forum"
    },
    "Live Chat": {
        "technical_name": "im_livechat",
        "primary_models": ["im_livechat.channel"],
        "description": "Real-time customer chat"
    },
    "eLearning": {
        "technical_name": "website_slides",
        "primary_models": ["slide.channel", "slide.slide", "slide.question"],
        "description": "Online courses and learning"
    },
    
    # INVENTORY & MANUFACTURING
    "Inventory": {
        "technical_name": "stock",
        "primary_models": ["stock.warehouse", "stock.location", "stock.picking", "stock.move", "stock.quant"],
        "description": "Warehouse management"
    },
    "Manufacturing": {
        "technical_name": "mrp",
        "primary_models": ["mrp.production", "mrp.bom", "mrp.routing", "mrp.workcenter"],
        "description": "Manufacturing resource planning"
    },
    "PLM": {
        "technical_name": "mrp_plm",
        "primary_models": ["mrp.eco", "mrp.eco.stage"],
        "description": "Product lifecycle management"
    },
    "Purchase": {
        "technical_name": "purchase",
        "primary_models": ["purchase.order", "purchase.order.line"],
        "description": "Purchase orders and vendor management"
    },
    "Maintenance": {
        "technical_name": "maintenance",
        "primary_models": ["maintenance.equipment", "maintenance.request", "maintenance.stage", "maintenance.equipment.category"],
        "description": "Equipment maintenance"
    },
    "Quality": {
        "technical_name": "quality_control",
        "primary_models": ["quality.point", "quality.check", "quality.alert"],
        "description": "Quality control"
    },
    
    # HR
    "Employees": {
        "technical_name": "hr",
        "primary_models": ["hr.employee", "hr.department", "hr.job", "hr.employee.category"],
        "description": "Employee directory"
    },
    "Recruitment": {
        "technical_name": "hr_recruitment",
        "primary_models": ["hr.applicant", "hr.recruitment.stage", "hr.job"],
        "description": "Hiring and applicant tracking"
    },
    "Time Off": {
        "technical_name": "hr_holidays",
        "primary_models": ["hr.leave", "hr.leave.type", "hr.leave.allocation"],
        "description": "Leave management"
    },
    "Appraisals": {
        "technical_name": "hr_appraisal",
        "primary_models": ["hr.appraisal", "hr.appraisal.goal"],
        "description": "Performance reviews"
    },
    "Referrals": {
        "technical_name": "hr_referral",
        "primary_models": ["hr.referral.reward"],
        "description": "Employee referral program"
    },
    "Fleet": {
        "technical_name": "fleet",
        "primary_models": ["fleet.vehicle", "fleet.vehicle.model", "fleet.vehicle.log.services"],
        "description": "Vehicle management"
    },
    
    # MARKETING
    "Social Marketing": {
        "technical_name": "social",
        "primary_models": ["social.account", "social.post", "social.stream"],
        "description": "Social media management"
    },
    "Email Marketing": {
        "technical_name": "mass_mailing",
        "primary_models": ["mailing.mailing", "mailing.list", "mailing.contact"],
        "description": "Email campaigns"
    },
    "SMS Marketing": {
        "technical_name": "sms",
        "primary_models": ["sms.template", "sms.sms"],
        "description": "SMS campaigns"
    },
    "Events": {
        "technical_name": "event",
        "primary_models": ["event.event", "event.registration", "event.ticket"],
        "description": "Event management"
    },
    "Marketing Automation": {
        "technical_name": "marketing_automation",
        "primary_models": ["marketing.campaign", "marketing.activity"],
        "description": "Automated marketing workflows"
    },
    "Surveys": {
        "technical_name": "survey",
        "primary_models": ["survey.survey", "survey.question", "survey.user_input"],
        "description": "Survey creation and collection"
    },
    
    # SERVICES
    "Project": {
        "technical_name": "project",
        "primary_models": ["project.project", "project.task", "project.task.type", "project.tags"],
        "description": "Project management"
    },
    "Timesheets": {
        "technical_name": "hr_timesheet",
        "primary_models": ["account.analytic.line"],
        "description": "Time tracking"
    },
    "Field Service": {
        "technical_name": "industry_fsm",
        "primary_models": ["project.task"],  # Extended project.task
        "description": "Field service management"
    },
    "Helpdesk": {
        "technical_name": "helpdesk",
        "primary_models": ["helpdesk.ticket", "helpdesk.team", "helpdesk.stage", "helpdesk.tag", "helpdesk.sla"],
        "description": "Customer support tickets"
    },
    "Planning": {
        "technical_name": "planning",
        "primary_models": ["planning.slot", "planning.role"],
        "description": "Employee scheduling"
    },
    "Appointments": {
        "technical_name": "appointment",
        "primary_models": ["appointment.type", "appointment.invite"],
        "description": "Appointment scheduling"
    },
    
    # PRODUCTIVITY
    "Discuss": {
        "technical_name": "mail",
        "primary_models": ["mail.message", "mail.channel", "mail.activity"],
        "description": "Internal messaging"
    },
    "Approvals": {
        "technical_name": "approvals",
        "primary_models": ["approval.request", "approval.category", "approval.approver"],
        "description": "Approval workflows"
    },
    "IoT": {
        "technical_name": "iot",
        "primary_models": ["iot.device", "iot.box"],
        "description": "IoT device management"
    },
    "VoIP": {
        "technical_name": "voip",
        "primary_models": ["voip.phonecall"],
        "description": "Voice over IP calling"
    },
    "Knowledge": {
        "technical_name": "knowledge",
        "primary_models": ["knowledge.article"],
        "description": "Knowledge base"
    },
    "WhatsApp": {
        "technical_name": "whatsapp",
        "primary_models": ["whatsapp.template", "whatsapp.message"],
        "description": "WhatsApp integration"
    },
    
    # PLATFORM
    "Odoo Studio": {
        "technical_name": "web_studio",
        "primary_models": [],
        "description": "No-code app customization"
    },
    
    # ADDITIONAL MODULES (often bundled)
    "Repair": {
        "technical_name": "repair",
        "primary_models": ["repair.order", "repair.line"],
        "description": "Repair orders"
    },
    "Loyalty / Coupons": {
        "technical_name": "loyalty",
        "primary_models": ["loyalty.program", "loyalty.rule", "loyalty.reward"],
        "description": "Loyalty programs and coupons"
    },
    "Calendar": {
        "technical_name": "calendar",
        "primary_models": ["calendar.event", "calendar.attendee"],
        "description": "Calendar and meetings"
    },
    "Contacts": {
        "technical_name": "contacts",
        "primary_models": ["res.partner", "res.partner.category", "res.partner.title"],
        "description": "Contact management"
    },
    "Gamification": {
        "technical_name": "gamification",
        "primary_models": ["gamification.badge", "gamification.challenge", "gamification.goal"],
        "description": "Employee gamification"
    },
}

# =============================================================================
# CONFIGURATION ITEMS TO DISCOVER
# These are the reference data items we need to document
# =============================================================================

CONFIG_DISCOVERY = {
    # CRM
    "crm.stage": {"fields": ["name", "sequence", "is_won", "fold"]},
    "crm.tag": {"fields": ["name", "color"]},
    "crm.team": {"fields": ["name", "user_id", "active"]},
    "crm.lost.reason": {"fields": ["name"]},
    "utm.source": {"fields": ["name"]},
    "utm.medium": {"fields": ["name"]},
    "utm.campaign": {"fields": ["name"]},
    
    # Accounting
    "account.journal": {"fields": ["name", "type", "code"]},
    "account.account": {"fields": ["name", "code", "account_type"], "limit": 50},
    "account.tax": {"fields": ["name", "amount", "type_tax_use"]},
    "account.payment.term": {"fields": ["name"]},
    
    # Products
    "product.category": {"fields": ["name", "complete_name"]},
    "uom.uom": {"fields": ["name", "uom_type"]},
    "uom.category": {"fields": ["name"]},
    
    # Stock
    "stock.warehouse": {"fields": ["name", "code"]},
    "stock.location": {"fields": ["name", "usage", "complete_name"], "limit": 50},
    "stock.picking.type": {"fields": ["name", "code", "warehouse_id"]},
    
    # HR
    "hr.department": {"fields": ["name", "manager_id", "parent_id"]},
    "hr.job": {"fields": ["name", "department_id"]},
    "hr.employee.category": {"fields": ["name", "color"]},
    
    # Project
    "project.task.type": {"fields": ["name", "sequence"]},
    "project.tags": {"fields": ["name", "color"]},
    
    # Helpdesk
    "helpdesk.team": {"fields": ["name"]},
    "helpdesk.stage": {"fields": ["name", "sequence"]},
    "helpdesk.tag": {"fields": ["name", "color"]},
    
    # Maintenance
    "maintenance.equipment.category": {"fields": ["name", "technician_user_id"]},
    "maintenance.stage": {"fields": ["name", "sequence", "done"]},
    
    # Email Marketing
    "mailing.list": {"fields": ["name", "contact_count"]},
    
    # Documents
    "documents.folder": {"fields": ["name", "parent_folder_id"]},
    "documents.tag": {"fields": ["name", "color"]},
    
    # Blog
    "blog.blog": {"fields": ["name"]},
    "blog.tag": {"fields": ["name"]},
    
    # Subscriptions
    "sale.subscription.stage": {"fields": ["name", "category"]},
    "sale.subscription.plan": {"fields": ["name"]},
    
    # Planning
    "planning.role": {"fields": ["name", "color"]},
    
    # Approvals
    "approval.category": {"fields": ["name", "approval_type"]},
    
    # Leave Types
    "hr.leave.type": {"fields": ["name", "leave_type"]},
    
    # Quality
    "quality.point.test_type": {"fields": ["name"]},
    
    # Events
    "event.type": {"fields": ["name"]},
    
    # Surveys
    "survey.question.answer": {"fields": ["value"]},
    
    # Loyalty
    "loyalty.program": {"fields": ["name", "program_type"]},
    
    # Users & Companies
    "res.company": {"fields": ["name", "email", "phone"]},
    "res.users": {"fields": ["name", "login", "active"], "domain": [("active", "=", True)]},
}


class OdooMasterDiscovery:
    """Complete Odoo discovery and documentation generator."""
    
    def __init__(self):
        self.url = os.getenv("ODOO_URL")
        self.db = os.getenv("ODOO_DB")
        self.username = os.getenv("ODOO_USERNAME")
        self.password = os.getenv("ODOO_API_KEY")
        self.uid = None
        self.models = None
        
        # Discovery results
        self.all_models = []
        self.installed_apps = {}
        self.config_data = {}
        self.model_fields = {}
        self.errors = []
    
    def connect(self) -> bool:
        """Connect to Odoo."""
        try:
            common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
            self.uid = common.authenticate(self.db, self.username, self.password, {})
            if not self.uid:
                print("ERROR: Authentication failed")
                return False
            self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
            print(f"Connected to {self.url} as user ID {self.uid}")
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            return False
    
    def execute_kw(self, model: str, method: str, *args, **kwargs) -> Any:
        """Execute a method on an Odoo model."""
        return self.models.execute_kw(
            self.db, self.uid, self.password, 
            model, method, list(args), kwargs
        )
    
    def search_read(self, model: str, domain: List = None, fields: List[str] = None,
                    limit: int = None) -> List[Dict]:
        """Search and read records."""
        domain = domain or []
        kwargs = {}
        if fields:
            kwargs['fields'] = fields
        if limit:
            kwargs['limit'] = limit
        try:
            return self.execute_kw(model, 'search_read', domain, **kwargs)
        except Exception as e:
            self.errors.append(f"search_read {model}: {str(e)}")
            return []
    
    def fields_get(self, model: str) -> Dict:
        """Get all fields for a model."""
        try:
            return self.execute_kw(model, 'fields_get', 
                                   attributes=['string', 'type', 'required', 'selection', 'relation'])
        except Exception as e:
            self.errors.append(f"fields_get {model}: {str(e)}")
            return {}
    
    # =========================================================================
    # DISCOVERY METHODS
    # =========================================================================
    
    def discover_all_models(self):
        """Get ALL models from ir.model."""
        print("\n" + "=" * 70)
        print("STEP 1: Discovering ALL Models from ir.model")
        print("=" * 70)
        
        models = self.search_read('ir.model', [], 
                                  fields=['model', 'name', 'state', 'transient'])
        self.all_models = models
        
        # Organize by prefix (module)
        model_by_prefix = defaultdict(list)
        for m in models:
            prefix = m['model'].split('.')[0] if '.' in m['model'] else m['model']
            model_by_prefix[prefix].append(m)
        
        print(f"\nFound {len(models)} total models")
        print(f"Organized into {len(model_by_prefix)} prefixes:")
        
        # Show top prefixes
        sorted_prefixes = sorted(model_by_prefix.items(), key=lambda x: -len(x[1]))
        for prefix, models_list in sorted_prefixes[:20]:
            print(f"  {prefix}: {len(models_list)} models")
        
        return model_by_prefix
    
    def check_installed_apps(self):
        """Check which apps from the catalog are installed."""
        print("\n" + "=" * 70)
        print("STEP 2: Checking Installed Apps Against Official Catalog")
        print("=" * 70)
        
        all_model_names = {m['model'] for m in self.all_models}
        
        for app_name, app_info in ODOO_APP_CATALOG.items():
            primary_models = app_info['primary_models']
            if not primary_models:
                # Skip apps with no primary models (like Studio)
                continue
            
            # Check if any primary model exists
            found_models = [m for m in primary_models if m in all_model_names]
            
            if found_models:
                self.installed_apps[app_name] = {
                    'technical_name': app_info['technical_name'],
                    'found_models': found_models,
                    'missing_models': [m for m in primary_models if m not in all_model_names],
                    'description': app_info['description'],
                    'installed': True,
                }
                print(f"  [INSTALLED] {app_name}")
            else:
                self.installed_apps[app_name] = {
                    'technical_name': app_info['technical_name'],
                    'installed': False,
                }
                print(f"  [NOT FOUND] {app_name}")
    
    def discover_configuration_data(self):
        """Get all configuration data (stages, tags, types, etc.)."""
        print("\n" + "=" * 70)
        print("STEP 3: Discovering Configuration Data")
        print("=" * 70)
        
        all_model_names = {m['model'] for m in self.all_models}
        
        for model_name, config in CONFIG_DISCOVERY.items():
            if model_name not in all_model_names:
                print(f"  [SKIP] {model_name} - model not found")
                continue
            
            try:
                domain = config.get('domain', [])
                limit = config.get('limit')
                fields = config['fields']
                
                # Check if fields exist
                model_fields = self.fields_get(model_name)
                valid_fields = [f for f in fields if f in model_fields]
                
                if not valid_fields:
                    print(f"  [SKIP] {model_name} - no valid fields")
                    continue
                
                records = self.search_read(model_name, domain, valid_fields, limit)
                
                if records:
                    self.config_data[model_name] = records
                    print(f"  [OK] {model_name}: {len(records)} records")
                else:
                    print(f"  [EMPTY] {model_name}: no records")
                    
            except Exception as e:
                print(f"  [ERROR] {model_name}: {str(e)}")
                self.errors.append(f"{model_name}: {str(e)}")
    
    def discover_model_fields(self, models: List[str] = None):
        """Get field definitions for key models."""
        print("\n" + "=" * 70)
        print("STEP 4: Discovering Model Fields")
        print("=" * 70)
        
        # Default to primary models from installed apps
        if not models:
            models = set()
            for app_info in self.installed_apps.values():
                if app_info.get('installed'):
                    models.update(app_info.get('found_models', []))
        
        all_model_names = {m['model'] for m in self.all_models}
        
        for model_name in sorted(models):
            if model_name not in all_model_names:
                continue
            
            try:
                fields = self.fields_get(model_name)
                self.model_fields[model_name] = {
                    'total_fields': len(fields),
                    'required': [f for f, d in fields.items() if d.get('required')],
                    'field_types': {f: d.get('type') for f, d in fields.items()},
                    'relations': {f: d.get('relation') for f, d in fields.items() 
                                  if d.get('type') in ('many2one', 'one2many', 'many2many')},
                }
                print(f"  [OK] {model_name}: {len(fields)} fields")
            except Exception as e:
                print(f"  [ERROR] {model_name}: {str(e)}")
    
    # =========================================================================
    # REPORT GENERATION
    # =========================================================================
    
    def generate_summary_report(self) -> str:
        """Generate a human-readable summary."""
        lines = []
        lines.append("=" * 80)
        lines.append("ODOO MASTER DISCOVERY REPORT")
        lines.append(f"Generated: {datetime.now().isoformat()}")
        lines.append(f"Instance: {self.url}")
        lines.append("=" * 80)
        
        # Installed Apps
        lines.append("\n## INSTALLED APPS")
        lines.append("-" * 40)
        installed = [a for a, i in self.installed_apps.items() if i.get('installed')]
        not_installed = [a for a, i in self.installed_apps.items() if not i.get('installed')]
        
        lines.append(f"Installed: {len(installed)}")
        for app in sorted(installed):
            info = self.installed_apps[app]
            lines.append(f"  + {app} ({info['technical_name']})")
        
        lines.append(f"\nNot Installed: {len(not_installed)}")
        for app in sorted(not_installed):
            lines.append(f"  - {app}")
        
        # Configuration Data Summary
        lines.append("\n## CONFIGURATION DATA")
        lines.append("-" * 40)
        for model, records in sorted(self.config_data.items()):
            lines.append(f"{model}: {len(records)} records")
        
        # Errors
        if self.errors:
            lines.append("\n## ERRORS ENCOUNTERED")
            lines.append("-" * 40)
            for error in self.errors:
                lines.append(f"  ! {error}")
        
        return "\n".join(lines)
    
    def generate_json_export(self, filepath: str):
        """Export discovery data to JSON."""
        data = {
            'generated_at': datetime.now().isoformat(),
            'url': self.url,
            'total_models': len(self.all_models),
            'installed_apps': self.installed_apps,
            'config_data': self.config_data,
            'model_fields': self.model_fields,
            'errors': self.errors,
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        print(f"\nExported to: {filepath}")
    
    def run_full_discovery(self):
        """Run the complete discovery process."""
        if not self.connect():
            return
        
        # Run all discovery steps
        self.discover_all_models()
        self.check_installed_apps()
        self.discover_configuration_data()
        self.discover_model_fields()
        
        # Generate reports
        print("\n" + "=" * 70)
        print("GENERATING REPORTS")
        print("=" * 70)
        
        summary = self.generate_summary_report()
        print(summary)
        
        # Save to files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # JSON export
        json_path = f"tools-and-utilities/odoo_discovery_{timestamp}.json"
        self.generate_json_export(json_path)
        
        # Summary text
        summary_path = f"tools-and-utilities/odoo_discovery_{timestamp}.txt"
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary)
        print(f"Summary saved to: {summary_path}")
        
        return summary


if __name__ == "__main__":
    discovery = OdooMasterDiscovery()
    discovery.run_full_discovery()







