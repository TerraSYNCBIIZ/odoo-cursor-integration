"""
ODOO GAP ANALYSIS
=================
This script finds EVERYTHING we might have missed in the documentation.
It will discover additional models, methods, and capabilities.
"""

import xmlrpc.client
import os
from dotenv import load_dotenv

load_dotenv()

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
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', 'replace').decode('ascii'))

# ============================================================================
# 1. HELPDESK MODULE (not fully documented)
# ============================================================================
safe_print("=" * 100)
safe_print("HELPDESK MODULE")
safe_print("=" * 100)

# Helpdesk Teams
safe_print("\n--- HELPDESK TEAMS (helpdesk.team) ---")
try:
    teams = execute_kw('helpdesk.team', 'search_read', [],
                       fields=['name', 'use_sla', 'use_rating', 'member_ids'])
    for t in teams:
        safe_print(f"  - ID {t['id']}: {t['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Helpdesk Stages
safe_print("\n--- HELPDESK STAGES (helpdesk.stage) ---")
try:
    stages = execute_kw('helpdesk.stage', 'search_read', [],
                        fields=['name', 'sequence', 'fold', 'is_close'])
    for s in stages:
        close = " [CLOSED]" if s.get('is_close') else ""
        safe_print(f"  - ID {s['id']}: {s['name']}{close} (seq: {s['sequence']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Helpdesk Tags
safe_print("\n--- HELPDESK TAGS (helpdesk.tag) ---")
try:
    tags = execute_kw('helpdesk.tag', 'search_read', [], fields=['name', 'color'])
    for t in tags:
        safe_print(f"  - ID {t['id']}: {t['name']} (color: {t.get('color', 0)})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Helpdesk Ticket Types
safe_print("\n--- HELPDESK TICKET TYPES ---")
try:
    # Check if there's a ticket type model
    ticket_fields = execute_kw('helpdesk.ticket', 'fields_get', 
                               attributes=['string', 'type', 'selection'])
    if 'ticket_type_id' in ticket_fields:
        safe_print("  ticket_type_id field exists")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 2. FIELD SERVICE MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("FIELD SERVICE MODULE")
safe_print("=" * 100)

# FSM Projects
safe_print("\n--- FSM PROJECTS ---")
try:
    fsm_projects = execute_kw('project.project', 'search_read',
                               [('is_fsm', '=', True)],
                               fields=['name', 'partner_id'])
    if fsm_projects:
        for p in fsm_projects:
            safe_print(f"  - ID {p['id']}: {p['name']}")
    else:
        safe_print("  No FSM projects found (is_fsm field may not exist)")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 3. SUBSCRIPTION MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("SUBSCRIPTION MODULE")
safe_print("=" * 100)

# Subscription Plans
safe_print("\n--- SUBSCRIPTION PLANS (sale.subscription.plan) ---")
try:
    plans = execute_kw('sale.subscription.plan', 'search_read', [],
                       fields=['name', 'billing_period', 'billing_period_unit'])
    for p in plans:
        safe_print(f"  - ID {p['id']}: {p['name']} ({p.get('billing_period', '')} {p.get('billing_period_unit', '')})")
except Exception as e:
    safe_print(f"  Error or module not installed: {e}")

# ============================================================================
# 4. EMAIL MARKETING / MASS MAILING
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("EMAIL MARKETING MODULE")
safe_print("=" * 100)

# Mailing Lists
safe_print("\n--- MAILING LISTS (mailing.list) ---")
try:
    lists = execute_kw('mailing.list', 'search_read', [],
                       fields=['name', 'contact_count', 'is_public'])
    for ml in lists:
        safe_print(f"  - ID {ml['id']}: {ml['name']} ({ml.get('contact_count', 0)} contacts)")
except Exception as e:
    safe_print(f"  Error: {e}")

# Mass Mailings
safe_print("\n--- MASS MAILINGS (mailing.mailing) ---")
try:
    mailings = execute_kw('mailing.mailing', 'search_read', [],
                          fields=['name', 'subject', 'state', 'sent'],
                          limit=10, order='create_date desc')
    for m in mailings:
        safe_print(f"  - ID {m['id']}: {m.get('subject', m['name'])} ({m['state']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 5. SIGN MODULE (Electronic Signatures)
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("SIGN MODULE")
safe_print("=" * 100)

# Sign Templates
safe_print("\n--- SIGN TEMPLATES (sign.template) ---")
try:
    templates = execute_kw('sign.template', 'search_read', [],
                           fields=['name', 'active'])
    for t in templates:
        safe_print(f"  - ID {t['id']}: {t['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Sign Requests
safe_print("\n--- SIGN REQUESTS (sign.request) ---")
try:
    requests = execute_kw('sign.request', 'search_read', [],
                          fields=['reference', 'state', 'template_id'],
                          limit=10, order='create_date desc')
    for r in requests:
        safe_print(f"  - ID {r['id']}: {r.get('reference', 'No ref')} ({r['state']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 6. DOCUMENTS MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("DOCUMENTS MODULE")
safe_print("=" * 100)

# Document Folders/Workspaces
safe_print("\n--- DOCUMENT FOLDERS (documents.document) ---")
try:
    # Get folder field info
    doc_fields = execute_kw('documents.document', 'fields_get', 
                            attributes=['string', 'type'])
    folder_field = None
    for fname, fdata in doc_fields.items():
        if 'folder' in fname.lower():
            folder_field = fname
            safe_print(f"  Found folder field: {fname}")
    
    # Get some documents
    docs = execute_kw('documents.document', 'search_read', [],
                      fields=['name', 'type', 'owner_id'],
                      limit=10)
    for d in docs:
        safe_print(f"  - ID {d['id']}: {d['name']} ({d.get('type', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Document Tags
safe_print("\n--- DOCUMENT TAGS (documents.tag) ---")
try:
    doc_tags = execute_kw('documents.tag', 'search_read', [],
                          fields=['name', 'color'])
    for t in doc_tags:
        safe_print(f"  - ID {t['id']}: {t['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 7. KNOWLEDGE MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("KNOWLEDGE MODULE")
safe_print("=" * 100)

# Knowledge Articles
safe_print("\n--- KNOWLEDGE ARTICLES (knowledge.article) ---")
try:
    articles = execute_kw('knowledge.article', 'search_read', [],
                          fields=['name', 'category', 'is_published'],
                          limit=10)
    for a in articles:
        safe_print(f"  - ID {a['id']}: {a['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 8. REPAIR MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("REPAIR MODULE")
safe_print("=" * 100)

# Repair Orders
safe_print("\n--- REPAIR ORDERS (repair.order) ---")
try:
    repairs = execute_kw('repair.order', 'search_read', [],
                         fields=['name', 'product_id', 'partner_id', 'state'],
                         limit=10, order='create_date desc')
    for r in repairs:
        safe_print(f"  - ID {r['id']}: {r['name']} ({r['state']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 9. MAINTENANCE MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("MAINTENANCE MODULE")
safe_print("=" * 100)

# Equipment
safe_print("\n--- EQUIPMENT (maintenance.equipment) ---")
try:
    equipment = execute_kw('maintenance.equipment', 'search_read', [],
                           fields=['name', 'category_id', 'technician_user_id'])
    for e in equipment:
        safe_print(f"  - ID {e['id']}: {e['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# Equipment Categories
safe_print("\n--- EQUIPMENT CATEGORIES (maintenance.equipment.category) ---")
try:
    eq_cats = execute_kw('maintenance.equipment.category', 'search_read', [],
                         fields=['name', 'technician_user_id'])
    for c in eq_cats:
        safe_print(f"  - ID {c['id']}: {c['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 10. POINT OF SALE MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("POINT OF SALE MODULE")
safe_print("=" * 100)

# POS Configs
safe_print("\n--- POS CONFIGURATIONS (pos.config) ---")
try:
    pos_configs = execute_kw('pos.config', 'search_read', [],
                             fields=['name', 'company_id', 'pricelist_id'])
    for c in pos_configs:
        safe_print(f"  - ID {c['id']}: {c['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 11. LOYALTY / COUPON PROGRAMS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("LOYALTY / COUPON MODULE")
safe_print("=" * 100)

# Loyalty Programs
safe_print("\n--- LOYALTY PROGRAMS (loyalty.program) ---")
try:
    programs = execute_kw('loyalty.program', 'search_read', [],
                          fields=['name', 'program_type', 'active'])
    for p in programs:
        safe_print(f"  - ID {p['id']}: {p['name']} ({p.get('program_type', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 12. SOCIAL MEDIA MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("SOCIAL MEDIA MODULE")
safe_print("=" * 100)

# Social Accounts
safe_print("\n--- SOCIAL ACCOUNTS (social.account) ---")
try:
    accounts = execute_kw('social.account', 'search_read', [],
                          fields=['name', 'media_type', 'is_media_disconnected'])
    for a in accounts:
        safe_print(f"  - ID {a['id']}: {a['name']} ({a.get('media_type', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# Social Posts
safe_print("\n--- SOCIAL POSTS (social.post) ---")
try:
    posts = execute_kw('social.post', 'search_read', [],
                       fields=['message', 'state', 'published_date'],
                       limit=10, order='create_date desc')
    for p in posts:
        msg = str(p.get('message', ''))[:50] + '...' if p.get('message') else 'No message'
        safe_print(f"  - ID {p['id']}: {msg} ({p['state']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 13. MARKETING AUTOMATION
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("MARKETING AUTOMATION MODULE")
safe_print("=" * 100)

# Marketing Campaigns
safe_print("\n--- MARKETING CAMPAIGNS (marketing.campaign) ---")
try:
    campaigns = execute_kw('marketing.campaign', 'search_read', [],
                           fields=['name', 'state', 'model_id'])
    for c in campaigns:
        safe_print(f"  - ID {c['id']}: {c['name']} ({c['state']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 14. APPROVAL MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("APPROVAL MODULE")
safe_print("=" * 100)

# Approval Categories
safe_print("\n--- APPROVAL CATEGORIES (approval.category) ---")
try:
    categories = execute_kw('approval.category', 'search_read', [],
                            fields=['name', 'description', 'approval_type'])
    for c in categories:
        safe_print(f"  - ID {c['id']}: {c['name']} ({c.get('approval_type', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 15. EXPENSES MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("EXPENSES MODULE")
safe_print("=" * 100)

# Expense Categories (Products)
safe_print("\n--- EXPENSE PRODUCTS (product.product with can_be_expensed) ---")
try:
    expense_products = execute_kw('product.product', 'search_read',
                                  [('can_be_expensed', '=', True)],
                                  fields=['name', 'default_code', 'standard_price'],
                                  limit=20)
    for p in expense_products:
        safe_print(f"  - ID {p['id']}: {p['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 16. TIME OFF / LEAVE TYPES
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("TIME OFF MODULE")
safe_print("=" * 100)

# Leave Types
safe_print("\n--- LEAVE TYPES (hr.leave.type) ---")
try:
    leave_types = execute_kw('hr.leave.type', 'search_read', [],
                             fields=['name', 'request_unit', 'allocation_validation_type'])
    for lt in leave_types:
        safe_print(f"  - ID {lt['id']}: {lt['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 17. PLANNING MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PLANNING MODULE")
safe_print("=" * 100)

# Planning Roles
safe_print("\n--- PLANNING ROLES (planning.role) ---")
try:
    roles = execute_kw('planning.role', 'search_read', [],
                       fields=['name', 'color'])
    for r in roles:
        safe_print(f"  - ID {r['id']}: {r['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 18. RECRUITMENT MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("RECRUITMENT MODULE")
safe_print("=" * 100)

# Recruitment Stages
safe_print("\n--- RECRUITMENT STAGES (hr.recruitment.stage) ---")
try:
    rec_stages = execute_kw('hr.recruitment.stage', 'search_read', [],
                            fields=['name', 'sequence', 'fold'])
    for s in rec_stages:
        safe_print(f"  - ID {s['id']}: {s['name']} (seq: {s['sequence']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 19. VOIP MODULE
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("VOIP MODULE")
safe_print("=" * 100)

# Check VOIP configuration
safe_print("\n--- VOIP CONFIGURATION ---")
try:
    voip_fields = execute_kw('res.users', 'fields_get', 
                             attributes=['string', 'type'])
    voip_related = [f for f in voip_fields.keys() if 'voip' in f.lower() or 'sip' in f.lower()]
    if voip_related:
        safe_print(f"  VOIP-related user fields: {voip_related}")
    else:
        safe_print("  No VOIP fields found on res.users")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 20. WEBSITE BLOG
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("WEBSITE BLOG MODULE")
safe_print("=" * 100)

# Blog Posts
safe_print("\n--- BLOG POSTS (blog.post) ---")
try:
    posts = execute_kw('blog.post', 'search_read', [],
                       fields=['name', 'blog_id', 'is_published', 'visits'],
                       limit=10, order='create_date desc')
    for p in posts:
        pub = "Published" if p.get('is_published') else "Draft"
        safe_print(f"  - ID {p['id']}: {p['name']} ({pub}, {p.get('visits', 0)} visits)")
except Exception as e:
    safe_print(f"  Error: {e}")

# Blog Categories
safe_print("\n--- BLOGS (blog.blog) ---")
try:
    blogs = execute_kw('blog.blog', 'search_read', [],
                       fields=['name', 'active'])
    for b in blogs:
        safe_print(f"  - ID {b['id']}: {b['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 21. SURVEYS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("SURVEY MODULE")
safe_print("=" * 100)

# Surveys
safe_print("\n--- SURVEYS (survey.survey) ---")
try:
    surveys = execute_kw('survey.survey', 'search_read', [],
                         fields=['title', 'state', 'access_mode'])
    for s in surveys:
        safe_print(f"  - ID {s['id']}: {s.get('title', 'No title')} ({s['state']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 22. FORUM
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("FORUM MODULE")
safe_print("=" * 100)

# Forums
safe_print("\n--- FORUMS (forum.forum) ---")
try:
    forums = execute_kw('forum.forum', 'search_read', [],
                        fields=['name', 'active'])
    for f in forums:
        safe_print(f"  - ID {f['id']}: {f['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 23. eLEARNING / SLIDES
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("eLEARNING / SLIDES MODULE")
safe_print("=" * 100)

# Channels (Courses)
safe_print("\n--- SLIDE CHANNELS/COURSES (slide.channel) ---")
try:
    channels = execute_kw('slide.channel', 'search_read', [],
                          fields=['name', 'channel_type', 'is_published'])
    for c in channels:
        safe_print(f"  - ID {c['id']}: {c['name']} ({c.get('channel_type', 'N/A')})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 24. GAMIFICATION
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("GAMIFICATION MODULE")
safe_print("=" * 100)

# Badges
safe_print("\n--- BADGES (gamification.badge) ---")
try:
    badges = execute_kw('gamification.badge', 'search_read', [],
                        fields=['name', 'level', 'rule_auth'])
    for b in badges:
        safe_print(f"  - ID {b['id']}: {b['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 25. FULL CRM STAGES (retry without team_id)
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("CRM STAGES (RETRY)")
safe_print("=" * 100)

try:
    stages = execute_kw('crm.stage', 'search_read', [],
                        fields=['name', 'sequence', 'is_won', 'fold'],
                        order='sequence')
    for s in stages:
        won = " [WON]" if s.get('is_won') else ""
        fold = " [FOLDED]" if s.get('fold') else ""
        safe_print(f"  - ID {s['id']}: {s['name']}{won}{fold} (seq: {s['sequence']})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 26. SALE ORDER CLOSE REASONS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("SALE ORDER CLOSE REASONS")
safe_print("=" * 100)

try:
    reasons = execute_kw('sale.order.close.reason', 'search_read', [],
                         fields=['name'])
    for r in reasons:
        safe_print(f"  - ID {r['id']}: {r['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 27. PRICELISTS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("PRICELISTS")
safe_print("=" * 100)

try:
    pricelists = execute_kw('product.pricelist', 'search_read', [],
                            fields=['name', 'currency_id', 'company_id', 'active'])
    for p in pricelists:
        safe_print(f"  - ID {p['id']}: {p['name']}")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# 28. BANK ACCOUNTS
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("BANK ACCOUNTS")
safe_print("=" * 100)

try:
    banks = execute_kw('res.partner.bank', 'search_read', [],
                       fields=['acc_number', 'partner_id', 'bank_id'])
    for b in banks:
        partner = b['partner_id'][1] if b.get('partner_id') else 'N/A'
        safe_print(f"  - ID {b['id']}: {b['acc_number']} ({partner})")
except Exception as e:
    safe_print(f"  Error: {e}")

# ============================================================================
# FINAL: Count all accessible models by category
# ============================================================================
safe_print("\n" + "=" * 100)
safe_print("FINAL MODEL COUNT BY CATEGORY")
safe_print("=" * 100)

try:
    all_models = execute_kw('ir.model', 'search_read', [],
                            fields=['model', 'name'], order='model')
    
    prefixes = {}
    for m in all_models:
        prefix = m['model'].split('.')[0]
        prefixes[prefix] = prefixes.get(prefix, 0) + 1
    
    for prefix, count in sorted(prefixes.items(), key=lambda x: -x[1])[:30]:
        safe_print(f"  {prefix}: {count} models")
    
    safe_print(f"\n  TOTAL: {len(all_models)} models")
except Exception as e:
    safe_print(f"  Error: {e}")

safe_print("\n" + "=" * 100)
safe_print("GAP ANALYSIS COMPLETE")
safe_print("=" * 100)







