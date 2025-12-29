"""
Odoo API Client - Comprehensive Integration
============================================
This client provides full CRUD operations and business methods for TerraSync's Odoo instance.
It is designed to be used by the AI agent to automate workflows.

USAGE:
    from odoo_client import OdooClient
    client = OdooClient()
    client.connect()
    
    # Get recent POs
    pos = client.get_purchase_orders(limit=5)
    
    # Attach a file to a PO
    client.attach_file_to_record('purchase.order', po_id, '/path/to/file.pdf')
    
    # Create a vendor bill from a PO
    client.create_vendor_bill_from_po(po_id, amount_percent=0.4)
"""

import xmlrpc.client
import os
import base64
import mimetypes
from datetime import datetime, date
from typing import Optional, List, Dict, Any, Union
from dotenv import load_dotenv

# Load .env from this directory or parent directory
env_path = os.path.join(os.path.dirname(__file__), '.env')
if not os.path.exists(env_path):
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(env_path)


class OdooClient:
    """
    Comprehensive Odoo API Client for TerraSync operations.
    
    Supported Operations:
    - CRUD on all models (Contacts, Leads, POs, Bills, Products, etc.)
    - File attachments to any record
    - Vendor Bill creation from Purchase Orders
    - CRM Lead/Opportunity management
    - Calendar events
    - And more...
    """
    
    def __init__(self):
        self.url = os.getenv("ODOO_URL")
        self.db = os.getenv("ODOO_DB")
        self.username = os.getenv("ODOO_USERNAME")
        self.password = os.getenv("ODOO_API_KEY")
        self.uid = None
        self.models = None
        self._connected = False

    # =========================================================================
    # CONNECTION
    # =========================================================================
    
    def connect(self) -> bool:
        """Authenticate and establish connection to Odoo."""
        try:
            common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
            self.uid = common.authenticate(self.db, self.username, self.password, {})
            if not self.uid:
                raise Exception("Authentication failed. Check your credentials.")
            self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
            self._connected = True
            return True
        except Exception as e:
            print(f"Error connecting to Odoo: {e}")
            return False

    def _ensure_connected(self):
        """Ensure we have an active connection."""
        if not self._connected:
            if not self.connect():
                raise Exception("Failed to connect to Odoo")

    def execute_kw(self, model: str, method: str, *args, **kwargs) -> Any:
        """Execute a method on an Odoo model."""
        self._ensure_connected()
        return self.models.execute_kw(self.db, self.uid, self.password, model, method, list(args), kwargs)

    # =========================================================================
    # GENERIC CRUD OPERATIONS (work on any model)
    # =========================================================================
    
    def search(self, model: str, domain: List = None, limit: int = None, order: str = None) -> List[int]:
        """Search for record IDs matching the domain."""
        domain = domain or []
        kwargs = {}
        if limit:
            kwargs['limit'] = limit
        if order:
            kwargs['order'] = order
        return self.execute_kw(model, 'search', domain, **kwargs)

    def search_read(self, model: str, domain: List = None, fields: List[str] = None, 
                    limit: int = None, order: str = None, offset: int = None) -> List[Dict]:
        """Search and read records in one call."""
        domain = domain or []
        kwargs = {}
        if fields:
            kwargs['fields'] = fields
        if limit:
            kwargs['limit'] = limit
        if order:
            kwargs['order'] = order
        if offset:
            kwargs['offset'] = offset
        return self.execute_kw(model, 'search_read', domain, **kwargs)

    def read(self, model: str, ids: List[int], fields: List[str] = None) -> List[Dict]:
        """Read specific records by ID."""
        kwargs = {}
        if fields:
            kwargs['fields'] = fields
        return self.execute_kw(model, 'read', ids, **kwargs)

    def create(self, model: str, vals: Dict) -> int:
        """Create a new record. Returns the new record ID."""
        return self.execute_kw(model, 'create', vals)

    def write(self, model: str, ids: List[int], vals: Dict) -> bool:
        """Update existing records."""
        return self.execute_kw(model, 'write', ids, vals)

    def unlink(self, model: str, ids: List[int]) -> bool:
        """Delete records."""
        return self.execute_kw(model, 'unlink', ids)

    def fields_get(self, model: str, attributes: List[str] = None) -> Dict:
        """Get field definitions for a model."""
        attributes = attributes or ['string', 'type', 'required', 'selection']
        return self.execute_kw(model, 'fields_get', attributes=attributes)

    # =========================================================================
    # PURCHASE ORDERS
    # =========================================================================
    
    def get_purchase_orders(self, limit: int = 10, state: str = None, vendor_id: int = None) -> List[Dict]:
        """Get purchase orders with optional filters."""
        domain = []
        if state:
            domain.append(('state', '=', state))
        if vendor_id:
            domain.append(('partner_id', '=', vendor_id))
        
        fields = ['name', 'partner_id', 'amount_total', 'amount_untaxed', 'amount_tax',
                  'state', 'date_order', 'invoice_status', 'order_line', 'invoice_ids',
                  'origin', 'partner_ref', 'user_id', 'currency_id']
        return self.search_read('purchase.order', domain, fields=fields, limit=limit, order='date_order desc')

    def get_po_by_name(self, po_name: str) -> Optional[Dict]:
        """Get a specific PO by its name (e.g., 'P00013')."""
        results = self.search_read('purchase.order', [('name', '=', po_name)])
        return results[0] if results else None

    def get_po_by_id(self, po_id: int) -> Optional[Dict]:
        """Get a specific PO by its ID."""
        results = self.read('purchase.order', [po_id])
        return results[0] if results else None

    def get_po_lines(self, po_id: int) -> List[Dict]:
        """Get the order lines for a purchase order."""
        po = self.read('purchase.order', [po_id], ['order_line'])
        if not po:
            return []
        line_ids = po[0].get('order_line', [])
        if not line_ids:
            return []
        return self.read('purchase.order.line', line_ids, 
                        ['product_id', 'name', 'product_qty', 'price_unit', 'price_subtotal'])

    def confirm_purchase_order(self, po_id: int) -> bool:
        """Confirm a draft purchase order (RFQ -> PO)."""
        return self.execute_kw('purchase.order', 'button_confirm', [po_id])

    # =========================================================================
    # VENDOR BILLS (account.move with move_type='in_invoice')
    # =========================================================================
    
    def get_vendor_bills(self, limit: int = 10, state: str = None, vendor_id: int = None) -> List[Dict]:
        """Get vendor bills with optional filters."""
        domain = [('move_type', '=', 'in_invoice')]
        if state:
            domain.append(('state', '=', state))
        if vendor_id:
            domain.append(('partner_id', '=', vendor_id))
        
        fields = ['name', 'partner_id', 'amount_total', 'amount_untaxed', 'amount_tax',
                  'state', 'invoice_date', 'invoice_date_due', 'payment_state', 
                  'invoice_origin', 'ref']
        return self.search_read('account.move', domain, fields=fields, limit=limit, order='invoice_date desc')

    def create_vendor_bill_from_po(self, po_id: int, amount_percent: float = 1.0, 
                                    reference: str = None) -> Optional[int]:
        """
        Create a vendor bill from a purchase order.
        
        Args:
            po_id: The ID of the purchase order
            amount_percent: Fraction of the PO to bill (0.4 for 40%, 1.0 for 100%)
            reference: Optional vendor reference (their invoice number)
            
        Returns:
            The ID of the created bill, or None on failure
        """
        # Get the PO details
        po = self.get_po_by_id(po_id)
        if not po:
            print(f"Purchase Order ID {po_id} not found")
            return None
        
        # Get PO lines
        lines = self.get_po_lines(po_id)
        if not lines:
            print(f"No lines found on PO {po['name']}")
            return None
        
        # Build invoice lines
        invoice_lines = []
        for line in lines:
            product_id = line['product_id'][0] if line['product_id'] else False
            invoice_lines.append((0, 0, {
                'product_id': product_id,
                'name': line['name'],
                'quantity': line['product_qty'] * amount_percent,
                'price_unit': line['price_unit'],
            }))
        
        # Create the bill
        bill_vals = {
            'move_type': 'in_invoice',
            'partner_id': po['partner_id'][0],
            'invoice_date': date.today().isoformat(),
            'invoice_origin': po['name'],
            'ref': reference or f"{int(amount_percent * 100)}% of {po['name']}",
            'invoice_line_ids': invoice_lines,
        }
        
        try:
            bill_id = self.create('account.move', bill_vals)
            print(f"Created draft vendor bill ID {bill_id} for {int(amount_percent * 100)}% of {po['name']}")
            return bill_id
        except Exception as e:
            print(f"Error creating bill: {e}")
            return None

    def post_vendor_bill(self, bill_id: int) -> bool:
        """Post/confirm a draft vendor bill."""
        return self.execute_kw('account.move', 'action_post', [bill_id])

    # =========================================================================
    # FILE ATTACHMENTS
    # =========================================================================
    
    def attach_file_to_record(self, model: str, record_id: int, file_path: str, 
                               description: str = None) -> Optional[int]:
        """
        Attach a file to any Odoo record.
        
        Args:
            model: The model name (e.g., 'purchase.order', 'crm.lead')
            record_id: The ID of the record to attach to
            file_path: Path to the file on disk
            description: Optional description
            
        Returns:
            The ID of the created attachment, or None on failure
        """
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return None
        
        # Read and encode the file
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        file_base64 = base64.b64encode(file_content).decode('utf-8')
        file_name = os.path.basename(file_path)
        mime_type, _ = mimetypes.guess_type(file_path)
        
        attachment_vals = {
            'name': file_name,
            'datas': file_base64,
            'res_model': model,
            'res_id': record_id,
            'mimetype': mime_type or 'application/octet-stream',
            'type': 'binary',
        }
        
        if description:
            attachment_vals['description'] = description
        
        try:
            attachment_id = self.create('ir.attachment', attachment_vals)
            print(f"Attached '{file_name}' to {model} ID {record_id} (attachment ID: {attachment_id})")
            return attachment_id
        except Exception as e:
            print(f"Error attaching file: {e}")
            return None

    def get_attachments(self, model: str, record_id: int) -> List[Dict]:
        """Get all attachments for a record."""
        return self.search_read('ir.attachment', 
                                [('res_model', '=', model), ('res_id', '=', record_id)],
                                fields=['name', 'mimetype', 'file_size', 'create_date', 'description'])

    # =========================================================================
    # CRM (Leads & Opportunities)
    # =========================================================================
    
    def get_leads(self, limit: int = 20, stage_id: int = None, user_id: int = None) -> List[Dict]:
        """Get CRM leads/opportunities."""
        domain = []
        if stage_id:
            domain.append(('stage_id', '=', stage_id))
        if user_id:
            domain.append(('user_id', '=', user_id))
        
        fields = ['name', 'partner_id', 'contact_name', 'email_from', 'phone', 
                  'stage_id', 'user_id', 'expected_revenue', 'probability', 
                  'date_deadline', 'type', 'priority']
        return self.search_read('crm.lead', domain, fields=fields, limit=limit, order='create_date desc')

    def get_crm_stages(self) -> List[Dict]:
        """Get all CRM pipeline stages."""
        return self.search_read('crm.stage', [], 
                                fields=['name', 'sequence', 'is_won', 'fold'],
                                order='sequence')

    def create_lead(self, name: str, contact_name: str = None, email: str = None, 
                    phone: str = None, company: str = None, description: str = None,
                    expected_revenue: float = None) -> int:
        """Create a new CRM lead."""
        vals = {
            'name': name,
            'type': 'lead',
        }
        if contact_name:
            vals['contact_name'] = contact_name
        if email:
            vals['email_from'] = email
        if phone:
            vals['phone'] = phone
        if company:
            vals['partner_name'] = company
        if description:
            vals['description'] = description
        if expected_revenue:
            vals['expected_revenue'] = expected_revenue
        
        return self.create('crm.lead', vals)

    def move_lead_to_stage(self, lead_id: int, stage_id: int) -> bool:
        """Move a lead to a different pipeline stage."""
        return self.write('crm.lead', [lead_id], {'stage_id': stage_id})

    def convert_lead_to_opportunity(self, lead_id: int) -> bool:
        """Convert a lead to an opportunity."""
        return self.write('crm.lead', [lead_id], {'type': 'opportunity'})

    # =========================================================================
    # CONTACTS (res.partner)
    # =========================================================================
    
    def get_contacts(self, limit: int = 50, is_company: bool = None, 
                     customer: bool = None, supplier: bool = None) -> List[Dict]:
        """Get contacts/partners."""
        domain = []
        if is_company is not None:
            domain.append(('is_company', '=', is_company))
        if customer:
            domain.append(('customer_rank', '>', 0))
        if supplier:
            domain.append(('supplier_rank', '>', 0))
        
        fields = ['name', 'email', 'phone', 'mobile', 'is_company', 'parent_id',
                  'street', 'city', 'state_id', 'country_id', 'zip',
                  'customer_rank', 'supplier_rank']
        return self.search_read('res.partner', domain, fields=fields, limit=limit, order='name')

    def get_contact_by_email(self, email: str) -> Optional[Dict]:
        """Find a contact by email."""
        results = self.search_read('res.partner', [('email', '=', email)])
        return results[0] if results else None

    def create_contact(self, name: str, email: str = None, phone: str = None,
                       is_company: bool = False, parent_id: int = None,
                       street: str = None, city: str = None, zip_code: str = None) -> int:
        """Create a new contact."""
        vals = {
            'name': name,
            'is_company': is_company,
        }
        if email:
            vals['email'] = email
        if phone:
            vals['phone'] = phone
        if parent_id:
            vals['parent_id'] = parent_id
        if street:
            vals['street'] = street
        if city:
            vals['city'] = city
        if zip_code:
            vals['zip'] = zip_code
        
        return self.create('res.partner', vals)

    # =========================================================================
    # PRODUCTS
    # =========================================================================
    
    def get_products(self, limit: int = 50, product_type: str = None) -> List[Dict]:
        """Get products."""
        domain = []
        if product_type:
            domain.append(('type', '=', product_type))
        
        fields = ['name', 'default_code', 'list_price', 'standard_price', 'type',
                  'categ_id', 'qty_available', 'virtual_available']
        return self.search_read('product.product', domain, fields=fields, limit=limit, order='name')

    def get_product_by_sku(self, sku: str) -> Optional[Dict]:
        """Find a product by its internal reference (SKU)."""
        results = self.search_read('product.product', [('default_code', '=', sku)])
        return results[0] if results else None

    # =========================================================================
    # SALES ORDERS
    # =========================================================================
    
    def get_sales_orders(self, limit: int = 10, state: str = None, customer_id: int = None) -> List[Dict]:
        """Get sales orders."""
        domain = []
        if state:
            domain.append(('state', '=', state))
        if customer_id:
            domain.append(('partner_id', '=', customer_id))
        
        fields = ['name', 'partner_id', 'amount_total', 'amount_untaxed',
                  'state', 'date_order', 'invoice_status', 'user_id']
        return self.search_read('sale.order', domain, fields=fields, limit=limit, order='date_order desc')

    # =========================================================================
    # CALENDAR EVENTS
    # =========================================================================
    
    def get_calendar_events(self, limit: int = 20, start_date: str = None) -> List[Dict]:
        """Get calendar events."""
        domain = []
        if start_date:
            domain.append(('start', '>=', start_date))
        
        fields = ['name', 'start', 'stop', 'allday', 'partner_ids', 'user_id',
                  'location', 'description']
        return self.search_read('calendar.event', domain, fields=fields, limit=limit, order='start desc')

    def create_calendar_event(self, name: str, start: str, stop: str = None,
                               duration_hours: float = None, partner_ids: List[int] = None, 
                               location: str = None, description: str = None,
                               videocall_source: str = None, allday: bool = False) -> int:
        """
        Create a calendar event (syncs to Google Calendar if connected).
        
        Args:
            name: Meeting subject/title
            start: Start datetime as string 'YYYY-MM-DD HH:MM:SS' (in UTC)
            stop: End datetime (optional if duration_hours provided)
            duration_hours: Duration in hours (e.g., 0.5 = 30 min, 1.0 = 1 hour)
            partner_ids: List of res.partner IDs to invite as attendees
            location: Physical location or address
            description: Meeting agenda/notes (HTML supported)
            videocall_source: 'google_meet' or 'discuss' to auto-create video link
            allday: True for all-day events
            
        Returns:
            Created calendar.event ID
            
        Note:
            - If Google Calendar sync is enabled, event syncs automatically
            - Attendees receive invites if they have email addresses in Odoo
            - To get a Google Meet link, set videocall_source='google_meet'
        """
        from datetime import datetime as dt, timedelta
        
        vals = {
            'name': name,
            'start': start,
            'allday': allday,
        }
        
        # Handle duration vs explicit stop time - Odoo requires explicit stop
        if stop:
            vals['stop'] = stop
        else:
            # Calculate stop from start + duration
            duration = duration_hours if duration_hours else 0.5  # Default 30 minutes
            start_dt = dt.strptime(start, "%Y-%m-%d %H:%M:%S")
            stop_dt = start_dt + timedelta(hours=duration)
            vals['stop'] = stop_dt.strftime("%Y-%m-%d %H:%M:%S")
            
        if partner_ids:
            vals['partner_ids'] = [(6, 0, partner_ids)]
        if location:
            vals['location'] = location
        if description:
            vals['description'] = description
        if videocall_source:
            vals['videocall_source'] = videocall_source
        
        return self.create('calendar.event', vals)
    
    def schedule_meeting_with_contact(self, contact_id: int, title: str, 
                                       date: str, time: str, duration_minutes: int = 30,
                                       description: str = None, include_video: bool = True) -> Dict:
        """
        High-level helper to schedule a meeting with a contact.
        
        Args:
            contact_id: res.partner ID of the contact
            title: Meeting title
            date: Date as 'YYYY-MM-DD'
            time: Time as 'HH:MM' (24-hour, in LOCAL time - will be converted to UTC)
            duration_minutes: Duration in minutes (default 30)
            description: Optional meeting agenda
            include_video: If True, creates a Google Meet link
            
        Returns:
            Dict with event_id, start, contact info
        """
        from datetime import datetime, timedelta
        
        # Get contact info
        contact = self.search_read('res.partner', [('id', '=', contact_id)], 
                                   fields=['name', 'email'])[0]
        
        # Convert local time to UTC (assuming Eastern Time, -5 hours)
        # Odoo expects UTC for datetime fields
        local_dt = datetime.strptime(f"{date} {time}:00", "%Y-%m-%d %H:%M:%S")
        utc_dt = local_dt + timedelta(hours=5)  # EST to UTC
        
        start_utc = utc_dt.strftime("%Y-%m-%d %H:%M:%S")
        
        # Create the event
        event_id = self.create_calendar_event(
            name=title,
            start=start_utc,
            duration_hours=duration_minutes / 60.0,  # Convert to hours
            partner_ids=[contact_id],
            description=description,
            videocall_source='google_meet' if include_video else None
        )
        
        return {
            'event_id': event_id,
            'contact_name': contact['name'],
            'contact_email': contact.get('email'),
            'start_local': f"{date} {time}",
            'duration_minutes': duration_minutes
        }

    # =========================================================================
    # PROJECTS & TASKS
    # =========================================================================
    
    def get_projects(self, limit: int = 20) -> List[Dict]:
        """Get projects."""
        fields = ['name', 'partner_id', 'user_id', 'date_start', 'date',
                  'task_count', 'privacy_visibility']
        return self.search_read('project.project', [], fields=fields, limit=limit, order='name')

    def get_tasks(self, project_id: int = None, limit: int = 50) -> List[Dict]:
        """Get project tasks."""
        domain = []
        if project_id:
            domain.append(('project_id', '=', project_id))
        
        fields = ['name', 'project_id', 'user_ids', 'stage_id', 'priority',
                  'date_deadline', 'state']
        return self.search_read('project.task', domain, fields=fields, limit=limit, order='priority desc, date_deadline')

    # =========================================================================
    # INVENTORY/STOCK
    # =========================================================================
    
    def get_stock_pickings(self, limit: int = 20, state: str = None) -> List[Dict]:
        """Get stock pickings (receipts/deliveries)."""
        domain = []
        if state:
            domain.append(('state', '=', state))
        
        fields = ['name', 'partner_id', 'picking_type_id', 'origin', 'state',
                  'scheduled_date', 'date_done', 'move_ids']
        return self.search_read('stock.picking', domain, fields=fields, limit=limit, order='scheduled_date desc')

    # =========================================================================
    # CHATTER / MESSAGES
    # =========================================================================
    
    def post_message(self, model: str, record_id: int, body: str, 
                     message_type: str = 'comment') -> int:
        """Post a message to a record's chatter."""
        return self.execute_kw(model, 'message_post', [record_id], 
                               body=body, message_type=message_type)

    def get_messages(self, model: str, record_id: int, limit: int = 20) -> List[Dict]:
        """Get chatter messages for a record."""
        return self.search_read('mail.message', 
                                [('model', '=', model), ('res_id', '=', record_id)],
                                fields=['body', 'author_id', 'date', 'message_type'],
                                limit=limit, order='date desc')

    # =========================================================================
    # UTILITY METHODS
    # =========================================================================
    
    def get_model_info(self, model: str) -> Dict:
        """Get information about a model (fields, required fields, etc.)."""
        fields = self.fields_get(model)
        required = [f for f, d in fields.items() if d.get('required')]
        selection_fields = {f: d['selection'] for f, d in fields.items() if d.get('type') == 'selection' and d.get('selection')}
        
        return {
            'model': model,
            'total_fields': len(fields),
            'required_fields': required,
            'selection_fields': selection_fields,
        }

    def search_everywhere(self, query: str, models: List[str] = None) -> Dict[str, List[Dict]]:
        """Search for a term across multiple models."""
        models = models or ['res.partner', 'crm.lead', 'sale.order', 'purchase.order', 'product.product']
        results = {}
        
        for model in models:
            try:
                # Search in name field (most models have this)
                found = self.search_read(model, [('name', 'ilike', query)], 
                                         fields=['name', 'id'], limit=5)
                if found:
                    results[model] = found
            except:
                pass
        
        return results

    # =========================================================================
    # HELPDESK
    # =========================================================================
    
    def get_helpdesk_tickets(self, limit: int = 20, team_id: int = None) -> List[Dict]:
        """Get helpdesk tickets."""
        domain = []
        if team_id:
            domain.append(('team_id', '=', team_id))
        
        fields = ['name', 'partner_id', 'team_id', 'stage_id', 'tag_ids', 'create_date', 'user_id']
        return self.search_read('helpdesk.ticket', domain, fields=fields, limit=limit, order='create_date desc')

    def create_helpdesk_ticket(self, name: str, partner_id: int = None, team_id: int = 8,
                                description: str = None, tag_ids: List[int] = None) -> int:
        """Create a helpdesk ticket. Default team is SYNC Plan Support (ID 8)."""
        vals = {
            'name': name,
            'team_id': team_id,
        }
        if partner_id:
            vals['partner_id'] = partner_id
        if description:
            vals['description'] = description
        if tag_ids:
            vals['tag_ids'] = [(6, 0, tag_ids)]
        
        return self.create('helpdesk.ticket', vals)

    # =========================================================================
    # SIGN (Electronic Signatures)
    # =========================================================================
    
    def get_sign_requests(self, limit: int = 20, state: str = None) -> List[Dict]:
        """Get signature requests."""
        domain = []
        if state:
            domain.append(('state', '=', state))
        
        fields = ['reference', 'template_id', 'state', 'create_date']
        return self.search_read('sign.request', domain, fields=fields, limit=limit, order='create_date desc')

    def get_sign_templates(self) -> List[Dict]:
        """Get available signature templates."""
        return self.search_read('sign.template', [('active', '=', True)], fields=['name'])

    # =========================================================================
    # MAINTENANCE & EQUIPMENT
    # =========================================================================
    
    def get_equipment(self, category_id: int = None) -> List[Dict]:
        """Get maintenance equipment."""
        domain = []
        if category_id:
            domain.append(('category_id', '=', category_id))
        
        fields = ['name', 'category_id', 'partner_id', 'technician_user_id', 'serial_no']
        return self.search_read('maintenance.equipment', domain, fields=fields, order='name')

    def create_equipment(self, name: str, category_id: int = 1, partner_id: int = None,
                         serial_no: str = None, technician_user_id: int = None) -> int:
        """Create maintenance equipment. Default category is MOWER (ID 1)."""
        vals = {
            'name': name,
            'category_id': category_id,
        }
        if partner_id:
            vals['partner_id'] = partner_id
        if serial_no:
            vals['serial_no'] = serial_no
        if technician_user_id:
            vals['technician_user_id'] = technician_user_id
        
        return self.create('maintenance.equipment', vals)

    def create_maintenance_request(self, name: str, equipment_id: int, 
                                     maintenance_type: str = 'corrective') -> int:
        """Create a maintenance request."""
        return self.create('maintenance.request', {
            'name': name,
            'equipment_id': equipment_id,
            'maintenance_type': maintenance_type,
        })

    # =========================================================================
    # REPAIR ORDERS
    # =========================================================================
    
    def get_repair_orders(self, limit: int = 20, state: str = None) -> List[Dict]:
        """Get repair orders."""
        domain = []
        if state:
            domain.append(('state', '=', state))
        
        fields = ['name', 'product_id', 'partner_id', 'state', 'create_date']
        return self.search_read('repair.order', domain, fields=fields, limit=limit, order='create_date desc')

    # =========================================================================
    # EMAIL MARKETING
    # =========================================================================
    
    def get_mailing_lists(self) -> List[Dict]:
        """Get all mailing lists."""
        return self.search_read('mailing.list', [], fields=['name', 'contact_count', 'is_public'])

    def add_contact_to_mailing_list(self, name: str, email: str, list_ids: List[int]) -> int:
        """Add a contact to mailing list(s)."""
        return self.create('mailing.contact', {
            'name': name,
            'email': email,
            'list_ids': [(6, 0, list_ids)],
        })

    # =========================================================================
    # BLOG POSTS
    # =========================================================================
    
    def get_blog_posts(self, limit: int = 20, published_only: bool = True) -> List[Dict]:
        """Get blog posts."""
        domain = []
        if published_only:
            domain.append(('is_published', '=', True))
        
        fields = ['name', 'blog_id', 'is_published', 'visits', 'create_date']
        return self.search_read('blog.post', domain, fields=fields, limit=limit, order='create_date desc')

    def create_blog_post(self, name: str, blog_id: int = 1, content: str = '', 
                         publish: bool = False) -> int:
        """Create a blog post. Default blog is TERRASYNC Blog (ID 1)."""
        return self.create('blog.post', {
            'name': name,
            'blog_id': blog_id,
            'content': content,
            'is_published': publish,
        })

    # =========================================================================
    # SOCIAL MEDIA
    # =========================================================================
    
    def get_social_accounts(self) -> List[Dict]:
        """Get connected social media accounts."""
        return self.search_read('social.account', [], fields=['name', 'media_type'])

    def create_social_post(self, message: str, account_ids: List[int], 
                           post_method: str = 'now') -> int:
        """Create a social media post."""
        return self.create('social.post', {
            'message': message,
            'account_ids': [(6, 0, account_ids)],
            'post_method': post_method,
        })

    # =========================================================================
    # KNOWLEDGE BASE
    # =========================================================================
    
    def get_knowledge_articles(self, limit: int = 20) -> List[Dict]:
        """Get knowledge base articles."""
        return self.search_read('knowledge.article', [], 
                                fields=['name', 'create_date'], 
                                limit=limit, order='create_date desc')

    def create_knowledge_article(self, name: str, body: str = '') -> int:
        """Create a knowledge base article."""
        return self.create('knowledge.article', {
            'name': name,
            'body': body,
        })

    # =========================================================================
    # DOCUMENTS
    # =========================================================================
    
    def get_documents(self, limit: int = 50, folder_id: int = None) -> List[Dict]:
        """Get documents."""
        domain = []
        if folder_id:
            domain.append(('folder_id', '=', folder_id))
        
        fields = ['name', 'folder_id', 'type', 'owner_id', 'create_date']
        return self.search_read('documents.document', domain, fields=fields, limit=limit, order='create_date desc')

    def get_document_tags(self) -> List[Dict]:
        """Get all document tags."""
        return self.search_read('documents.tag', [], fields=['name', 'color'])

    # =========================================================================
    # KNOWLEDGE BASE
    # =========================================================================
    
    # =========================================================================
    # TERRASYNC KNOWLEDGE STRUCTURE - Fortune 500 Style
    # =========================================================================
    # Last updated: 2025-12-23
    # Structure: 8 Pillars → Categories → Sub-categories → Articles
    
    # MAIN KNOWLEDGE IDS - All sections in one dictionary
    KNOWLEDGE_IDS = {
        # ===== PILLARS (Top-Level) =====
        'COMPANY': 257,              # 🏢 01 - Company
        'OPERATIONS': 262,           # ⚙️ 02 - Operations
        'SALES_MARKETING': 275,      # 📈 03 - Sales & Marketing
        'CUSTOMER_SUCCESS': 287,     # 🤝 04 - Customer Success
        'FINANCE_LEGAL': 297,        # 💼 05 - Finance & Legal
        'PEOPLE_CULTURE': 306,       # 👥 06 - People & Culture
        'TECHNOLOGY': 314,           # 💻 07 - Technology
        'STRATEGIC': 326,            # 🎯 08 - Strategic
        
        # ===== 01 - COMPANY =====
        'MISSION_VALUES': 258,       # 🎯 Mission & Values
        'ORGANIZATION': 259,         # 👥 Organization
        'POLICIES': 260,             # 📜 Policies
        'COMPANY_NEWS': 261,         # 📰 Company News
        
        # ===== 02 - OPERATIONS =====
        'SOPS': 263,                 # 📋 Standard Operating Procedures
        'SOP_KRESS': 264,            # 🤖 Kress SOPs
        'SOP_HUSQVARNA': 265,        # 🤖 Husqvarna SOPs
        'SOP_GENERAL': 266,          # 🔧 General Equipment
        'SOP_INSTALLATION': 267,     # 🔌 Installation
        'SOP_MAINTENANCE': 268,      # 🛠️ Maintenance
        'SOP_TROUBLESHOOTING': 269,  # 🔍 Troubleshooting
        'FIELD_OPS': 270,            # 🌿 Field Operations
        'SITE_CHECKLISTS': 271,      # ✅ Site Checklists
        'QUALITY_STANDARDS': 272,    # ⭐ Quality Standards
        'SAFETY': 273,               # 🦺 Safety Protocols
        'TOOLS_EQUIPMENT': 274,      # 🧰 Tools & Equipment
        
        # ===== 03 - SALES & MARKETING =====
        'SALES_PLAYBOOK': 276,       # 📘 Sales Playbook
        'SALES_PROCESS': 277,        # 🎯 Sales Process
        'DISCOVERY': 278,            # 🔎 Discovery & Qualification
        'PRESENTATIONS': 279,        # 📊 Presentations & Demos
        'PROPOSALS': 280,            # ✍️ Proposals & Closing
        'OBJECTIONS': 281,           # 💬 Objection Handling
        'CUSTOMER_PERSONAS': 282,    # 👤 Customer Personas
        'COMPETITORS': 283,          # 🏆 Competitor Analysis
        'MARKETING_MATERIALS': 284,  # 🎨 Marketing Materials
        'CASE_STUDIES': 285,         # 📖 Case Studies
        'EMAIL_TEMPLATES': 286,      # 📧 Email Templates
        
        # ===== 04 - CUSTOMER SUCCESS =====
        'ONBOARDING_CUSTOMER': 288,  # 🚀 Customer Onboarding
        'SUPPORT_PROCEDURES': 289,   # 🎧 Support Procedures
        'TROUBLESHOOTING_GUIDES': 290,  # 🔧 Troubleshooting Guides
        'FAQS': 291,                 # ❓ FAQs
        'BETA_SITES': 292,           # 🧪 Beta Sites
        'BETA_UT_GARDENS': 293,      # 🌱 UT Gardens
        'BETA_OHIO': 294,            # 📍 Ohio 7 Kress
        'BETA_ORANGE_LAKE': 295,     # 🍊 Orange Lake
        'BETA_INTERNATIONAL': 296,   # 🌍 International Sites
        
        # ===== 05 - FINANCE & LEGAL =====
        'FINANCIAL_OPS': 298,        # 💰 Financial Operations
        'ACCOUNTING': 299,           # 📊 Accounting Procedures
        'PAYROLL': 300,              # 💵 Payroll (NACHA)
        'EXPENSES': 301,             # 🧾 Expense Policies
        'LEGAL': 302,                # ⚖️ Legal & Compliance
        'CONTRACTS': 303,            # 📝 Contracts & Templates
        'COMPLIANCE': 304,           # ✅ Compliance
        'INVESTORS': 305,            # 📈 Investor Relations
        
        # ===== 06 - PEOPLE & CULTURE =====
        'EMPLOYEE_HANDBOOK': 307,    # 📖 Employee Handbook
        'HIRING': 308,               # 🎯 Hiring & Recruiting
        'JOB_DESCRIPTIONS': 309,     # 📄 Job Descriptions
        'INTERVIEW_RESOURCES': 310,  # 🎤 Interview Resources
        'ONBOARDING_EMPLOYEE': 311,  # 🚀 Employee Onboarding
        'BENEFITS': 312,             # 🎁 Benefits & Policies
        'TRAINING': 313,             # 📚 Training & Development
        
        # ===== 07 - TECHNOLOGY =====
        'SYSTEM_ACCESS': 315,        # 🔑 System Access
        'ACCOUNTS_PASSWORDS': 316,   # 🔐 Accounts & Passwords
        'VENDOR_PORTALS': 317,       # 🌐 Vendor Portals
        'INTEGRATIONS': 318,         # 🔗 Integrations & APIs
        'API_SPIIO': 319,            # 📡 Spiio
        'API_SOIL_SCOUT': 320,       # 🌱 Soil Scout
        'API_KORECHI': 321,          # 🤖 Korechi
        'API_MAINTAINME': 322,       # 📱 MaintainMe
        'TECH_DOCS': 323,            # 📚 Technical Documentation
        'ARCHITECTURE': 324,         # 🏗️ Architecture
        'DATA_ANALYTICS': 325,       # 📊 Data & Analytics
        
        # ===== 08 - STRATEGIC =====
        'VISION_GOALS': 327,         # 🚀 Company Vision & Goals
        'ROADMAP': 328,              # 🗺️ Product Roadmap
        'GROWTH_IDEAS': 329,         # 💡 Growth Ideas
        'FEATURE_REQUESTS': 330,     # ✨ Feature Requests
        'OKRS': 331,                 # 📊 OKRs & KPIs
        'MEETING_NOTES': 332,        # 📝 Meeting Notes
        'PROJECTS': 333,             # 📁 Projects
    }
    
    # Shortcut aliases for backward compatibility and convenience
    SOP_IDS = {
        'KRESS': 264,
        'HUSQVARNA': 265,
        'GENERAL': 266,
        'INSTALLATION': 267,
        'MAINTENANCE': 268,
        'TROUBLESHOOTING': 269,
    }
    
    BETA_IDS = {
        'UT_GARDENS': 293,
        'OHIO': 294,
        'ORANGE_LAKE': 295,
        'INTERNATIONAL': 296,
    }
    
    API_IDS = {
        'SPIIO': 319,
        'SOIL_SCOUT': 320,
        'KORECHI': 321,
        'MAINTAINME': 322,
    }
    
    def get_knowledge_articles(self, parent_id: int = None, limit: int = 50) -> List[Dict]:
        """Get knowledge articles, optionally filtered by parent."""
        domain = []
        if parent_id:
            domain.append(('parent_id', '=', parent_id))
        
        fields = ['name', 'body', 'parent_id', 'icon', 'category', 'sequence', 
                  'internal_permission', 'is_locked']
        return self.search_read('knowledge.article', domain, fields=fields, 
                               limit=limit, order='sequence')
    
    def create_knowledge_article(self, name: str, body: str = None, 
                                  parent_id: int = None, icon: str = None,
                                  category: str = 'workspace',
                                  internal_permission: str = 'write') -> int:
        """
        Create a knowledge article.
        
        Args:
            name: Article title
            body: Article content (HTML supported)
            parent_id: Parent article ID (use KNOWLEDGE_IDS for reference)
            icon: Emoji icon for the article
            category: 'workspace' (shared), 'private', or 'shared'
            internal_permission: 'write' (everyone can edit), 'read' (view only), 
                                 'none' (members only)
            
        Returns:
            Created article ID
        """
        vals = {
            'name': name,
            'category': category,
            'internal_permission': internal_permission,  # Ensure visibility
        }
        if body:
            vals['body'] = body
        if parent_id:
            vals['parent_id'] = parent_id
        if icon:
            vals['icon'] = icon
            
        return self.create('knowledge.article', vals)
    
    def create_sop(self, title: str, content: str, sop_category: str = 'TROUBLESHOOTING',
                   icon: str = '📋') -> int:
        """
        Create a Standard Operating Procedure in Odoo Knowledge.
        
        Args:
            title: SOP title
            content: SOP content (HTML supported, use <h2>, <ol>, <ul>, etc.)
            sop_category: Key from SOP_IDS or KNOWLEDGE_IDS 
                          ('KRESS', 'HUSQVARNA', 'SOP_KRESS', 'SOP_TROUBLESHOOTING', etc.)
                          or an integer parent_id
            icon: Emoji icon (default: 📋)
            
        Returns:
            Created article ID
        """
        # Resolve category to parent_id
        if isinstance(sop_category, str):
            # Check SOP_IDS first (short names), then KNOWLEDGE_IDS (full names)
            parent_id = (
                self.SOP_IDS.get(sop_category) or
                self.KNOWLEDGE_IDS.get(sop_category) or
                self.KNOWLEDGE_IDS.get(f'SOP_{sop_category}') or
                self.SOP_IDS['TROUBLESHOOTING']  # fallback
            )
        else:
            parent_id = sop_category
            
        return self.create_knowledge_article(
            name=title,
            body=content,
            parent_id=parent_id,
            icon=icon,
            category='workspace'
        )
    
    def store_knowledge(self, title: str, content: str, 
                        section: str = 'COMPANY', icon: str = '📄') -> int:
        """
        Store knowledge/documentation in Odoo.
        
        Args:
            title: Article title
            content: Content (HTML supported)
            section: Key from KNOWLEDGE_IDS (e.g., 'SOP_KRESS', 'API_SPIIO', 'CONTRACTS')
                     or an integer parent_id
            icon: Emoji icon
            
        Returns:
            Created article ID
        """
        # Resolve section to parent_id
        if isinstance(section, str):
            parent_id = (
                self.KNOWLEDGE_IDS.get(section) or
                self.SOP_IDS.get(section) or
                self.BETA_IDS.get(section) or
                self.API_IDS.get(section) or
                self.KNOWLEDGE_IDS['COMPANY']  # fallback to Company pillar
            )
        else:
            parent_id = section
            
        return self.create_knowledge_article(
            name=title,
            body=content,
            parent_id=parent_id,
            icon=icon,
            category='workspace'
        )
    
    def update_knowledge_article(self, article_id: int, name: str = None, 
                                  body: str = None, icon: str = None) -> bool:
        """Update an existing knowledge article."""
        vals = {}
        if name:
            vals['name'] = name
        if body:
            vals['body'] = body
        if icon:
            vals['icon'] = icon
            
        if vals:
            return self.write('knowledge.article', [article_id], vals)
        return True
    
    def find_knowledge_article(self, search_term: str) -> List[Dict]:
        """Search for knowledge articles by name."""
        domain = [('name', 'ilike', search_term)]
        fields = ['name', 'body', 'parent_id', 'icon']
        return self.search_read('knowledge.article', domain, fields=fields, limit=20)


# =============================================================================
# MAIN - Test the client
# =============================================================================

if __name__ == "__main__":
    client = OdooClient()
    if client.connect():
        print("Successfully connected to Odoo!")
        print(f"URL: {client.url}")
        print(f"Database: {client.db}")
        print(f"User ID: {client.uid}")
        
        print("\n" + "=" * 60)
        print("RECENT PURCHASE ORDERS")
        print("=" * 60)
        pos = client.get_purchase_orders(limit=5)
        for po in pos:
            partner = po['partner_id'][1] if isinstance(po['partner_id'], (list, tuple)) else "N/A"
            print(f"- {po['name']}: {partner} | ${po['amount_total']:,.2f} | {po['state']} | Billing: {po.get('invoice_status', 'N/A')}")
        
        print("\n" + "=" * 60)
        print("RECENT VENDOR BILLS")
        print("=" * 60)
        bills = client.get_vendor_bills(limit=5)
        for bill in bills:
            partner = bill['partner_id'][1] if isinstance(bill['partner_id'], (list, tuple)) else "N/A"
            name = bill['name'] if bill['name'] else "Draft"
            print(f"- {name}: {partner} | ${bill['amount_total']:,.2f} | {bill['state']}")
        
        print("\n" + "=" * 60)
        print("CRM PIPELINE")
        print("=" * 60)
        stages = client.get_crm_stages()
        for stage in stages:
            won = " (WON)" if stage.get('is_won') else ""
            print(f"  {stage['sequence']}. {stage['name']}{won}")
        
        print("\n" + "=" * 60)
        print("RECENT LEADS")
        print("=" * 60)
        leads = client.get_leads(limit=5)
        for lead in leads:
            stage = lead['stage_id'][1] if lead.get('stage_id') else "No Stage"
            revenue = f"${lead.get('expected_revenue', 0):,.0f}" if lead.get('expected_revenue') else "N/A"
            print(f"- {lead['name']}: {stage} | {revenue}")
        
        print("\n" + "=" * 60)
        print("KNOWLEDGE BASE")
        print("=" * 60)
        kb = client.get_knowledge_articles(limit=5)
        for article in kb:
            parent = article['parent_id'][1] if article.get('parent_id') else "ROOT"
            print(f"- {article['name']} (in: {parent})")
        
    else:
        print("Failed to connect.")
