# Push FinCloud to GitHub

## Quick Method (Using the Script)

1. **Run the script:**
   ```bash
   push_to_github.bat
   ```

2. **Follow the prompts** to enter your GitHub username and repository name

3. **Create the repository on GitHub** (the script will guide you)

4. **Push the code**

## Manual Method

### Step 1: Create Repository on GitHub

1. Go to https://github.com/new
2. Repository name: `FinCloud` (or your preferred name)
3. Description: `Bayesian Optimization Powered Portfolio Optimization Platform`
4. Choose **Public** or **Private**
5. **DO NOT** check "Initialize with README"
6. Click **"Create repository"**

### Step 2: Push to GitHub

```bash
cd C:\Users\adeen\OneDrive\Desktop\FinCloud

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/FinCloud.git

# Rename branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

### Step 3: Authentication

If prompted for credentials:

**Option A: Personal Access Token (Recommended)**
1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token with `repo` scope
3. Use token as password when pushing

**Option B: SSH Keys**
1. Generate SSH key: `ssh-keygen -t ed25519 -C "your_email@example.com"`
2. Add to GitHub: Settings → SSH and GPG keys
3. Change remote URL: `git remote set-url origin git@github.com:USERNAME/FinCloud.git`

## Verify Upload

After pushing, visit:
- `https://github.com/YOUR_USERNAME/FinCloud`

You should see all your files!

## What's Included

✅ Complete backend (FastAPI)
✅ Frontend (Next.js)
✅ Kubernetes manifests
✅ Docker configurations
✅ Sample dataset
✅ Documentation
✅ All source code

## Next Steps

After uploading:
1. Add a GitHub Actions workflow for CI/CD
2. Set up GitHub Pages for documentation
3. Add issue templates
4. Create releases for versions

