<!-- We used Claude to help up write this README file to make sure that other people will 
be able to run our project. I asked it to come up with a list of prerequisites and required
steps that they would need to complete to run this project successfully. Afterwards, I 
verified and edited the output by making sure that these steps work to set up the environment
and all that people would need to run this. It is correct that these are all steps that a 
new member of the team would need to do to make everything run right because these are also
steps we had to take when setting up. It also explained how to set up Google Cloud Run and 
deploy it on GCP. Finally, it made the tables since I do not know how to make markdown tables.-->

# Cville Eats — Charlottesville Restaurant Reviews

A Django web app for browsing Charlottesville restaurants, reading and writing
reviews, keeping a profile, and moderating users. CS 4750 (Database Systems)
final project.

https://cville-eats-686562844951.us-east4.run.app/welcome/ 
- **Database:** MySQL 8.0 on Google Cloud SQL — project `cs4750db-511816`,
  instance `cs4750recovered`, database `restaurant_reviews`
- **App:** Django 5.2 (Python), Google sign-in through django-allauth

## Run locally

You need Python 3.12 or newer and Git.

1. **Clone and create a virtual environment** (from the repo root):

   ```bash
   python -m venv venv
   source venv/bin/activate          # Windows: venv\Scripts\activate
   pip install -r cvillerestaurants/requirements.txt
   ```

   `mysqlclient` needs MySQL client libraries. Windows usually installs a
   prebuilt wheel. macOS: `brew install mysql-client pkg-config` first.
   Linux: `sudo apt install default-libmysqlclient-dev pkg-config python3-dev`.

2. **Create `cvillerestaurants/.env`** (next to `manage.py`).
   Get the values from the team:

   ```bash
   DJANGO_SECRET_KEY=
   GOOGLE_CLIENT_ID=
   GOOGLE_CLIENT_SECRET=
   DB_HOST=136.23.95.246
   DB_USER=cville_app
   DB_PASSWORD=''
   ```

3. **Allow your computer to reach the database.** Since Cloud SQL only accepts connections from approved IP addresses, you need to find your IPv4 address, then 
   ask the database admin (Jennifer) to add it under Cloud SQL → cs4750recovered → Connections → Networking → Authorized networks. You will need to redo this every time you are on a new network. If you are getting a "Can't connect … (10060)" or "(timed out)" error you probably need to do this.

4. **Run the app:**

   ```bash
   cd cvillerestaurants
   python manage.py check
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000/.

The app connects to MySQL over an encrypted (TLS) connection (you can tell because `ssl_mode=REQUIRED` in `settings.py`). Don't remove this...the database account
uses MySQL 8's `caching_sha2_password` login which needs encryption.


## Accounts and roles

| Account | Used by | Can do |
| --- | --- | --- |
| `cville_app` (role `cville_app_role`) | The web app | Read restaurant data; read/write users, reviews, friends, preferences and bans; run the 3 procedures. No schema changes |
| `Jeff`, `Annie`, `Nat`, `Jen` (role `cville_dev_role`) | Team members | Read/write all data and change the schema in `restaurant_reviews`, but not DROP tables |
| `root` | Admin only | Running DB changes |

## Features → tables

| Page | What it does | Tables |
| --- | --- | --- |
| Browse | Search by name, filter by price and rating, sort | `restaurant`, `reviews`, `restaurant_photos` |
| Restaurant page | Photos, hours, location, reviews; add or edit your review | `restaurant`, `restaurant_photos`, `restaurant_hours`, `restaurant_location`, `reviews`, `user` |
| Cuisines | Restaurants grouped by cuisine | `restaurant_cuisine`, `restaurant`, `reviews`, `restaurant_photos` |
| My Profile | Edit profile, edit and delete your reviews, friends, preferences | `user`, `reviews`, `friends_with`, `user_preferences` |
| Friends | Your friends list | `friends_with`, `user` |
| Moderation (moderators only) | Ban and unban users | `moderates`, `user` (via `sp_ban_user` and the moderates triggers) |

## Deploy to Google Cloud Run

The live app runs on Cloud Run (service cville-eats, region us-east4) and is built from the Dockerfile in the repo root. It connects to Cloud SQL through Cloud Run’s built-in Cloud SQL connecton (a socket at /cloudsql/cs4750db-511816:us-east4:cs4750recovered), so it does not need an authorized-network entry. The connection is already encrypted which is why we made DB_SSL_MODE=DISABLED. The secrets are stored in Secret Manager.

### The first time you set it up run: 

```bash
gcloud config set project cs4750db-511816
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com secretmanager.googleapis.com sqladmin.googleapis.com

# Each time you run the 3 lines below, it will ask you to set that secret, so it can be stored in Secret Manager
read -rs -p "Django secret key: " V; printf '%s' "$V" | gcloud secrets create django-secret-key --data-file=-; unset V; echo
read -rs -p "cville_app DB password: " V; printf '%s' "$V" | gcloud secrets create db-password --data-file=-; unset V; echo
read -rs -p "Google client secret: " V; printf '%s' "$V" | gcloud secrets create google-client-secret --data-file=-; unset V; echo

PROJECT_NUMBER=$(gcloud projects describe cs4750db-511816 --format='value(projectNumber)')
SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"
for ROLE in roles/cloudsql.client roles/secretmanager.secretAccessor roles/run.builder; do
  gcloud projects add-iam-policy-binding cs4750db-511816 --member="serviceAccount:$SA" --role="$ROLE" --condition=None
done
```

### First deploy

The first time you deploy, run gh auth login to clone the repo in Cloud Shell then run:

```bash
cd CS4750_Cville_Restaurant_Review
gcloud run deploy cville-eats --source . --region us-east4 --allow-unauthenticated \
  --add-cloudsql-instances cs4750db-511816:us-east4:cs4750recovered \
  --set-env-vars "DJANGO_DEBUG=False,DJANGO_ALLOWED_HOSTS=.run.app,DB_HOST=/cloudsql/cs4750db-511816:us-east4:cs4750recovered,DB_USER=cville_app,DB_SSL_MODE=DISABLED,GOOGLE_CLIENT_ID=<the client ID from .env>" \
  --set-secrets "DJANGO_SECRET_KEY=django-secret-key:latest,DB_PASSWORD=db-password:latest,GOOGLE_CLIENT_SECRET=google-client-secret:latest"
```

Answer Y to create an Artifact Registry repository.  Then it will build and print the service URL, which you will need for below (and also for accessing the site).

### After the first deployment, do the following:

1. Trust the URL for form posts: gcloud run services update cville-eats --region us-east4 --update-env-vars DJANGO_CSRF_TRUSTED_ORIGINS=https://<service URL>
2. Google sign-in: at Google Cloud project → APIs & Services → Credentials → Cville Eats Local Development → Authorized redirect URIs: add https://<service URL>/accounts/google/login/callback/

### Redeploy

You will need to redeploy every time someone pushes to main:
```bash
git pull
gcloud run deploy cville-eats --source . --region us-east4
```
The environment variables/secrets/Cloud SQL connection should not change.

### Help
- Logs: `gcloud run services logs read cville-eats --region us-east4 --limit 50`
- `ERROR 1370 … execute command denied … sp_ban_user`: the app account doesn't have procedure permissions. 
- `DisallowedHost` or `CSRF verification failed`: check `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` (after-deploy step 1).
