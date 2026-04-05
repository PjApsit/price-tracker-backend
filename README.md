# ☁️ Cloud-Based Price Comparison & Tracking System
### Cloud Computing Project — Option A (Free Tools Only)

---

## 🏗️ Architecture

```
User (Browser)
    │
    ▼
[Netlify]  ──── HTML Frontend (index.html)
    │               Chart.js price graph
    │               REST API calls
    ▼
[Oracle Cloud VM]  ──── Python Flask API   ← IaaS (your Cloud VM)
    │                     scraper.py
    │                     database.py
    ▼
[Supabase]  ──── PostgreSQL Cloud DB       ← Cloud Database
                  price_history table
                  (stores all search results)
```

**CC Concepts Used:**
- IaaS → Oracle Cloud VM (you provision & manage the server)
- PaaS → Render.com (manages deployment for you)
- SaaS → Your final app (delivered as a service via browser)
- Cloud DB → Supabase (managed cloud PostgreSQL)
- Elasticity → Cloud VM can scale if needed
- REST API → Flask exposes cloud endpoints

---

## 📁 Project Structure

```
price-tracker/
├── backend/
│   ├── app.py              ← Flask REST API (main server)
│   ├── scraper.py          ← Web scraper (books.toscrape.com)
│   ├── database.py         ← Supabase cloud DB connection
│   ├── requirements.txt    ← Python packages
│   ├── .env.example        ← Template for secret keys
│   └── .gitignore          ← Protects .env from GitHub
├── frontend/
│   └── index.html          ← Full dashboard UI
├── supabase_setup.sql      ← Run this in Supabase once
└── README.md               ← This file
```

---

## ✅ STEP 1: Set Up Supabase (Cloud Database)

1. Go to https://supabase.com → Sign up free
2. Click "New Project" → give it a name like `price-tracker`
3. Choose a region (Singapore is closest to India)
4. Wait ~2 minutes for it to set up
5. Go to **SQL Editor** (left sidebar) → **New Query**
6. Paste the contents of `supabase_setup.sql` → Click **Run**
7. Go to **Settings → API**
8. Copy:
   - **Project URL** → `https://xxxxx.supabase.co`
   - **anon public key** → long string starting with `eyJ...`
9. Save these — you'll need them in Step 3

---

## ✅ STEP 2: Set Up Oracle Cloud Free VM (IaaS)

> This is the "Cloud Computing" part — you are provisioning a VM on the cloud!

1. Go to https://cloud.oracle.com → Sign up (requires a credit card for verification but will NOT charge you)
2. After login → **Compute → Instances → Create Instance**
3. Settings:
   - Name: `price-tracker-vm`
   - Image: Ubuntu 22.04
   - Shape: VM.Standard.A1.Flex (Always Free — 1 OCPU, 6GB RAM)
   - Add your SSH key (or let Oracle generate one → Download it)
4. Click **Create** → wait ~3 minutes
5. Copy the **Public IP Address** of your VM
6. SSH into it:
   ```bash
   ssh -i your-key.pem ubuntu@YOUR_VM_IP
   ```

---

## ✅ STEP 3: Install & Run Backend on the VM

Once you're inside the Oracle Cloud VM via SSH:

```bash
# Update packages
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip git -y

# Upload your backend files (run this on YOUR laptop, not the VM)
# (replace YOUR_VM_IP with the actual IP)
scp -i your-key.pem -r ./backend ubuntu@YOUR_VM_IP:~/price-tracker/

# Back inside the VM — install Python packages
cd ~/price-tracker
pip3 install -r requirements.txt

# Create your .env file with your Supabase details
cp .env.example .env
nano .env
```

Inside nano, fill in:
```
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=eyJyour_anon_key_here
PORT=5000
```
Press `Ctrl+X` → `Y` → Enter to save.

```bash
# Test the server
python3 app.py
```

Open browser → `http://YOUR_VM_IP:5000` → you should see:
```json
{"status": "Cloud Price Tracker API is running ☁️"}
```

### Run it permanently (so it stays on after you disconnect):
```bash
# Open port 5000 in Oracle Cloud firewall:
# Go to Oracle Cloud → Networking → VCN → Security Lists
# Add Ingress Rule: TCP, Port 5000, Source 0.0.0.0/0

# Run with nohup so it stays running
nohup python3 app.py > server.log 2>&1 &
echo "Server running in background. PID: $!"
```

---

## ✅ STEP 4: Deploy Frontend to Netlify

1. Go to https://netlify.com → Sign up free
2. Open `frontend/index.html` in a text editor
3. Find this line near the top of the `<script>`:
   ```javascript
   const API_BASE = "http://localhost:5000";
   ```
4. Change it to your Oracle Cloud VM IP:
   ```javascript
   const API_BASE = "http://YOUR_VM_IP:5000";
   ```
5. Save the file
6. Go to Netlify → **Add New Site → Deploy Manually**
7. Drag and drop your `frontend/` folder into the box
8. Done! You get a free URL like `https://cool-name-123.netlify.app`

---

## ✅ STEP 5: Test the Full System

1. Open your Netlify URL in a browser
2. Search for: `the` (will find many books)
3. You should see:
   - ✅ Book cards with prices appear
   - ✅ "Data stored to Supabase" message
   - ✅ Price history chart loads
   - ✅ Recent activity section updates
4. Go to Supabase → Table Editor → `price_history` to see data saved

---

## 🎓 What to Say During Viva (CC Concepts)

| Concept | How it applies to your project |
|---------|-------------------------------|
| **IaaS** | Oracle Cloud VM — you provisioned a virtual server yourself |
| **PaaS** | Render/Netlify manages deployment, OS, runtime for you |
| **SaaS** | Your price tracker is delivered as a service via browser |
| **Cloud Database** | Supabase = managed PostgreSQL, no server to manage |
| **REST API** | Flask exposes `/api/search`, `/api/history` endpoints |
| **Scalability** | Oracle Cloud can resize VM up/down based on load |
| **Cloud Storage** | All price data persisted in cloud DB, not locally |
| **Web Scraping** | Automated data collection from the web |

---

## 🔧 API Endpoints (for Viva Demo)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check — API is running |
| `/api/search?q=keyword` | GET | Scrape prices, save to DB, return results |
| `/api/history?q=keyword` | GET | Get price history from cloud DB |
| `/api/recent` | GET | Get latest 20 DB records |

---

## 💡 Troubleshooting

**CORS Error in browser?**
→ Make sure `flask-cors` is installed and `CORS(app)` is in `app.py` ✓

**Cannot connect to API?**
→ Check Oracle Cloud Security List has port 5000 open
→ Make sure `nohup python3 app.py` is still running on the VM

**No results for my search?**
→ books.toscrape.com has ~1000 books. Try short keywords like `the`, `love`, `dark`, `secret`

**Supabase insert error?**
→ Make sure you ran `supabase_setup.sql` and the RLS policies are set

---

## 🆓 Cost = ₹0

| Service | Free Tier |
|---------|-----------|
| Oracle Cloud VM | Always free (never expires) |
| Supabase | 500MB free forever |
| Netlify | Free forever for static sites |
| books.toscrape.com | Free practice scraping site |
