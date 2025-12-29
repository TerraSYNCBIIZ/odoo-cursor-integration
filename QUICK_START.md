# Quick Start Guide

## 🚀 3-Minute Setup

### Option 1: Run the Setup Wizard (Recommended)

**Windows:** Double-click `SETUP.bat`

**Or run manually:**
```
python SETUP.py
```

The wizard will:
1. Ask for your Odoo credentials
2. Test your connection
3. Show your configuration

---

### Option 2: Manual Setup

1. **Copy `.env.template` to `.env`**

2. **Edit `.env` with your credentials:**
   ```
   ODOO_URL=https://yourcompany.odoo.com
   ODOO_DB=your_database
   ODOO_USERNAME=your.email@company.com
   ODOO_API_KEY=your_api_key
   ```

3. **Get your API Key from Odoo:**
   - Settings → Users → Your User → Action → API Keys → New

4. **Test:**
   ```
   python tools-and-utilities/odoo_client.py
   ```

---

## 📁 Copy to Your Project

After setup, copy these folders to your project:

```
your-project/
├── .cursor/          ← Copy from here
└── tools-and-utilities/  ← Copy from here
```

The AI will now understand how to work with Odoo!

---

## 🎯 Common Commands

```bash
# Show CRM pipeline
python tools-and-utilities/odoo_cli.py pipeline

# Search leads
python tools-and-utilities/odoo_cli.py leads --search "keyword"

# View a lead
python tools-and-utilities/odoo_cli.py lead --id 123

# Search contacts
python tools-and-utilities/odoo_cli.py contacts --search "name"
```

---

## ❓ Need Help?

- Run `python SETUP.py` to reconfigure
- Run `python tools-and-utilities/odoo_master_discovery.py` for full config
- Check the README.md for detailed documentation

