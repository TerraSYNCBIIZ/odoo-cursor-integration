#!/usr/bin/env python3
"""
Odoo CLI - Quick operations for TerraSync CRM

Usage:
    # Create a lead
    python odoo_cli.py lead --name "Holston Hills" --contact "Chris Dibble" --email "cdibble@holstonhills.com" --phone "+1 865-523-4119"
    
    # Search contacts
    python odoo_cli.py contacts --search "Holston"
    
    # Search leads
    python odoo_cli.py leads --search "golf"
    
    # Get lead details
    python odoo_cli.py lead --id 123
    
    # Update lead stage
    python odoo_cli.py lead --id 123 --stage "Presentation"
    
    # List pipeline
    python odoo_cli.py pipeline
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from odoo_client import OdooClient


def create_lead(client, args):
    """Create a new CRM lead."""
    vals = {
        'name': args.name,
        'type': 'lead',
    }
    
    if args.contact:
        vals['contact_name'] = args.contact
    if args.email:
        vals['email_from'] = args.email
    if args.phone:
        vals['phone'] = args.phone
    if args.company:
        vals['partner_name'] = args.company
    if args.revenue:
        vals['expected_revenue'] = float(args.revenue)
    if args.notes:
        vals['description'] = args.notes
    
    # Default to LinkedIn source (closest to Apollo)
    vals['source_id'] = 6
    
    lead_id = client.create('crm.lead', vals)
    print(f"Created lead #{lead_id}: {args.name}")
    return lead_id


def get_lead(client, lead_id):
    """Get lead details."""
    lead = client.search_read('crm.lead', 
        [('id', '=', lead_id)],
        fields=['name', 'contact_name', 'email_from', 'phone', 'partner_name', 
                'stage_id', 'expected_revenue', 'user_id', 'description']
    )
    
    if lead:
        l = lead[0]
        print(f"Lead #{l['id']}: {l['name']}")
        print(f"  Contact: {l.get('contact_name', 'N/A')}")
        print(f"  Email: {l.get('email_from', 'N/A')}")
        print(f"  Phone: {l.get('phone', 'N/A')}")
        print(f"  Company: {l.get('partner_name', 'N/A')}")
        print(f"  Stage: {l.get('stage_id', ['N/A', 'N/A'])[1] if l.get('stage_id') else 'N/A'}")
        print(f"  Revenue: ${l.get('expected_revenue', 0):,.2f}")
    else:
        print(f"Lead #{lead_id} not found")


def search_leads(client, search_term, limit=10):
    """Search leads by name."""
    leads = client.search_read('crm.lead',
        [('name', 'ilike', search_term)],
        fields=['name', 'contact_name', 'email_from', 'phone', 'stage_id', 'expected_revenue'],
        limit=limit,
        order='create_date desc'
    )
    
    print(f"Found {len(leads)} leads matching '{search_term}':")
    print("-" * 70)
    
    for l in leads:
        stage = l.get('stage_id', [None, 'N/A'])[1] if l.get('stage_id') else 'N/A'
        print(f"  #{l['id']}: {l['name']}")
        print(f"    Contact: {l.get('contact_name', 'N/A')} | {l.get('email_from', 'N/A')}")
        print(f"    Stage: {stage} | Revenue: ${l.get('expected_revenue', 0):,.0f}")
        print()


def search_contacts(client, search_term, limit=10):
    """Search contacts by name."""
    contacts = client.search_read('res.partner',
        ['|', ('name', 'ilike', search_term), ('email', 'ilike', search_term)],
        fields=['name', 'email', 'phone', 'is_company', 'parent_id'],
        limit=limit
    )
    
    print(f"Found {len(contacts)} contacts matching '{search_term}':")
    print("-" * 70)
    
    for c in contacts:
        company = c.get('parent_id', [None, ''])[1] if c.get('parent_id') else ('Company' if c.get('is_company') else '')
        print(f"  #{c['id']}: {c['name']}")
        print(f"    Email: {c.get('email', 'N/A')}")
        print(f"    Phone: {c.get('phone', 'N/A')}")
        if company:
            print(f"    Company: {company}")
        print()


def show_pipeline(client, limit=20):
    """Show current pipeline."""
    leads = client.search_read('crm.lead',
        [('type', '=', 'opportunity'), ('active', '=', True)],
        fields=['name', 'contact_name', 'stage_id', 'expected_revenue', 'probability'],
        limit=limit,
        order='expected_revenue desc'
    )
    
    print(f"Pipeline ({len(leads)} opportunities):")
    print("-" * 70)
    
    total_revenue = 0
    for l in leads:
        stage = l.get('stage_id', [None, 'N/A'])[1] if l.get('stage_id') else 'N/A'
        revenue = l.get('expected_revenue', 0)
        total_revenue += revenue
        print(f"  {l['name'][:40]:<40} | {stage[:20]:<20} | ${revenue:>10,.0f}")
    
    print("-" * 70)
    print(f"  {'TOTAL':<40} | {'':<20} | ${total_revenue:>10,.0f}")


def update_stage(client, lead_id, stage_name):
    """Update lead stage."""
    # Get stage ID by name
    stages = client.search_read('crm.stage', 
        [('name', 'ilike', stage_name)],
        fields=['name']
    )
    
    if not stages:
        print(f"Stage '{stage_name}' not found")
        print("Available stages:")
        all_stages = client.search_read('crm.stage', [], fields=['name'], order='sequence')
        for s in all_stages:
            print(f"  - {s['name']}")
        return
    
    stage_id = stages[0]['id']
    client.write('crm.lead', [lead_id], {'stage_id': stage_id})
    print(f"Lead #{lead_id} moved to stage: {stages[0]['name']}")


def main():
    parser = argparse.ArgumentParser(description='Odoo CLI for TerraSync')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Lead command
    lead_parser = subparsers.add_parser('lead', help='Create or view leads')
    lead_parser.add_argument('--id', type=int, help='Lead ID to view')
    lead_parser.add_argument('--name', '-n', help='Lead name (for creation)')
    lead_parser.add_argument('--contact', '-c', help='Contact name')
    lead_parser.add_argument('--email', '-e', help='Email')
    lead_parser.add_argument('--phone', '-p', help='Phone')
    lead_parser.add_argument('--company', help='Company name')
    lead_parser.add_argument('--revenue', '-r', help='Expected revenue')
    lead_parser.add_argument('--notes', help='Description/notes')
    lead_parser.add_argument('--stage', '-s', help='Update stage')
    
    # Leads search
    leads_parser = subparsers.add_parser('leads', help='Search leads')
    leads_parser.add_argument('--search', '-s', required=True, help='Search term')
    leads_parser.add_argument('--limit', '-l', type=int, default=10, help='Max results')
    
    # Contacts search
    contacts_parser = subparsers.add_parser('contacts', help='Search contacts')
    contacts_parser.add_argument('--search', '-s', required=True, help='Search term')
    contacts_parser.add_argument('--limit', '-l', type=int, default=10, help='Max results')
    
    # Pipeline
    pipeline_parser = subparsers.add_parser('pipeline', help='Show pipeline')
    pipeline_parser.add_argument('--limit', '-l', type=int, default=20, help='Max results')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Connect to Odoo
    client = OdooClient()
    if not client.connect():
        print("Failed to connect to Odoo")
        return
    
    if args.command == 'lead':
        if args.id and args.stage:
            update_stage(client, args.id, args.stage)
        elif args.id:
            get_lead(client, args.id)
        elif args.name:
            create_lead(client, args)
        else:
            print("Specify --id to view or --name to create")
    
    elif args.command == 'leads':
        search_leads(client, args.search, args.limit)
    
    elif args.command == 'contacts':
        search_contacts(client, args.search, args.limit)
    
    elif args.command == 'pipeline':
        show_pipeline(client, args.limit)


if __name__ == '__main__':
    main()

