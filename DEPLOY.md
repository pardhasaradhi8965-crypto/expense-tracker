# Deploy Expense Tracker to Vercel

## Prerequisites

1. A Vercel account (sign up at https://vercel.com)
2. GitHub account with the expense tracker repo pushed
3. A PostgreSQL database (recommended for production)

## Database Setup (Required for Vercel)

SQLite does not work on Vercel because serverless functions have no persistent file storage. Choose one:

### Option 1: Supabase (Recommended - Free tier available)

1. Create account at https://supabase.com
2. Create a new project
3. Go to **Settings** → **Database** → copy the connection string
4. Format: `postgresql://user:password@host:port/dbname?sslmode=require`

### Option 2: Railway

1. Sign up at https://railway.app
2. Create new PostgreSQL database
3. Copy connection string from Variables tab

### Option 3: Render

1. Sign up at https://render.com
2. Create new PostgreSQL database
3. Copy the internal connection string

## Step 1: Update Environment Variables

Update `config.py` with your production settings, then create environment variables in Vercel:

```
FLASK_ENV=production
SECRET_KEY=generate-a-strong-random-key-here
DATABASE_URL=postgresql://user:password@host/dbname
```

Generate a strong secret key:
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

## Step 2: Push Code to GitHub

```powershell
git init
git add .
git commit -m "Initial expense tracker deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/expense-tracker.git
git push -u origin main
```

## Step 3: Deploy on Vercel

### Option A: Using Vercel Dashboard (Easiest)

1. Go to https://vercel.com/new
2. Select **Import Git Repository**
3. Search for and select your `expense-tracker` repo
4. Click **Import**
5. Configure:
   - **Framework Preset**: Other
   - **Root Directory**: (leave blank)
6. Go to **Environment Variables** and add:
   - `FLASK_ENV` = `production`
   - `SECRET_KEY` = (your generated key)
   - `DATABASE_URL` = (your PostgreSQL connection string)
7. Click **Deploy**

### Option B: Using Vercel CLI

```powershell
npm install -g vercel
vercel login
vercel
```

Then add environment variables:

```powershell
vercel env add FLASK_ENV
vercel env add SECRET_KEY
vercel env add DATABASE_URL
```

## Step 4: Initialize Database

After first deployment, initialize the database tables:

```powershell
vercel env pull
python -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('Database tables created!')
"
```

## Step 5: Test

1. Open your Vercel deployment URL (e.g., https://expense-tracker-xxx.vercel.app)
2. Register a new account
3. Add an expense
4. Export CSV to verify functionality

## Troubleshooting

### "ModuleNotFoundError"
- Check `requirements.txt` includes all dependencies
- Run `pip install -r requirements.txt` locally to verify

### "Database connection refused"
- Verify `DATABASE_URL` is correct
- For Supabase, ensure SSL mode is enabled: `?sslmode=require`
- Check database credentials and network access

### "Internal Server Error"
- Check Vercel deployment logs:
  ```powershell
  vercel logs --follow
  ```

## Production Recommendations

1. **Use environment-specific configs**: Keep development vs production separate
2. **Enable HTTPS**: Vercel provides free SSL
3. **Monitor database**: Set up backups for your PostgreSQL database
4. **Add security headers**: Consider using Flask-Talisman
5. **Rate limit**: Add rate limiting to prevent abuse

## Rollback

To rollback a deployment:

```powershell
vercel rollback
```

Or through the Vercel dashboard: **Deployments** → select a previous version → **Rollback**
