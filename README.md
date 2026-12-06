<!-- We used Claude to help up write this README file to make sure that other people will 
be able to run our project. I asked it to come up with a list of prerequisites and required
steps that they would need to complete to run this project successfully. Afterwards, I 
verified and edited the output by making sure that these steps work to set up the environment
and all that people would need to run this. It is correct that these are all steps that a 
new member of the team would need to do to make everything run right because these are also
steps we had to take when setting up. It also explained how to set up Google Cloud Run and 
deploy it on GCP.-->

# Cville Eats — Charlottesville Restaurant Reviews

A Django web app for browsing Charlottesville restaurants, reading and writing
reviews, keeping a profile, and moderating users. CS 4750 (Database Systems)
final project.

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

3. **Allow your computer to reach the database.** Cloud SQL only accepts
   connections from approved IP addresses. Find your IPv4 address then 
   ask the database admin (Jennifer) to add it as `x.x.x.x/32` under 
   Cloud SQL → cs4750recovered → Connections → Networking →
   Authorized networks. Repeat whenever you change networks. A
   "Can't connect … (10060)" or "(timed out)" error means this step is needed.

4. **Run the app:**

   ```bash
   cd cvillerestaurants
   python manage.py check
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000/ and sign in with Google.

The app connects to MySQL over an encrypted (TLS) connection
(`ssl_mode=REQUIRED` in `settings.py`). Don't remove it b/c the database account
uses MySQL 8's `caching_sha2_password` login, which needs encryption.


## Accounts and roles

| Account | Used by | Can do |
| --- | --- | --- |
| `cville_app` (role `cville_app_role`) | The web app | Read restaurant data; read/write users, reviews, friends, preferences and bans; run the 3 procedures. No schema changes |
| `Jeff`, `dev_annie`, `dev_natalie`, `dev_jen` (role `cville_dev_role`) | Team members | Read/write all data and change the schema in `restaurant_reviews`, but not DROP tables |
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

The live app runs on **Cloud Run** (service `cville-eats`, region `us-east4`), built from the
`Dockerfile` in the repo root. It connects to Cloud SQL through Cloud Run's built-in Cloud SQL
connection (a socket at `/cloudsql/cs4750db-511816:us-east4:cs4750recovered`), so it needs no
authorized-network entry, and that connection is already encrypted (hence `DB_SSL_MODE=DISABLED`).
Secrets live in Secret Manager, never in the repo or the image.

### One-time setup (project admin, in Cloud Shell)

```bash
gcloud config set project cs4750db-511816
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com secretmanager.googleapis.com sqladmin.googleapis.com

# Store the 3 secrets. Each command asks for the value; nothing is shown or saved in history.
# For the Django key, make a new one: python3 -c "import secrets; print(secrets.token_urlsafe(50))"
read -rs -p "Django secret key: " V; printf '%s' "$V" | gcloud secrets create django-secret-key --data-file=-; unset V; echo
read -rs -p "cville_app DB password: " V; printf '%s' "$V" | gcloud secrets create db-password --data-file=-; unset V; echo
read -rs -p "Google client secret: " V; printf '%s' "$V" | gcloud secrets create google-client-secret --data-file=-; unset V; echo

# Let Cloud Run (and its builds) reach Cloud SQL and read the secrets.
PROJECT_NUMBER=$(gcloud projects describe cs4750db-511816 --format='value(projectNumber)')
SA="${PROJECT_NUMBER}-compute@developer.gserviceaccount.com"
for ROLE in roles/cloudsql.client roles/secretmanager.secretAccessor roles/run.builder; do
  gcloud projects add-iam-policy-binding cs4750db-511816 --member="serviceAccount:$SA" --role="$ROLE" --condition=None
done
```

### First deploy

From a copy of the repo in Cloud Shell (`git clone` it; for a private repo run `gh auth login`
first, or upload a zip):

```bash
cd CS4750_Cville_Restaurant_Review
gcloud run deploy cville-eats --source . --region us-east4 --allow-unauthenticated \
  --add-cloudsql-instances cs4750db-511816:us-east4:cs4750recovered \
  --set-env-vars "DJANGO_DEBUG=False,DJANGO_ALLOWED_HOSTS=.run.app,DB_HOST=/cloudsql/cs4750db-511816:us-east4:cs4750recovered,DB_USER=cville_app,DB_SSL_MODE=DISABLED,GOOGLE_CLIENT_ID=<the client ID from .env>" \
  --set-secrets "DJANGO_SECRET_KEY=django-secret-key:latest,DB_PASSWORD=db-password:latest,GOOGLE_CLIENT_SECRET=google-client-secret:latest"
```

Answer **Y** if it offers to create an Artifact Registry repository. The build takes a few
minutes and ends by printing the **Service URL** (`https://cville-eats-….us-east4.run.app`).

### After the first deploy

1. **Trust the URL for form posts:**
   `gcloud run services update cville-eats --region us-east4 --update-env-vars DJANGO_CSRF_TRUSTED_ORIGINS=https://<service URL host>`
2. **Google sign-in:** in the Google Cloud project that owns the OAuth client, go to
   APIs & Services → Credentials → the OAuth 2.0 Client ID → **Authorized redirect URIs**, and add
   `https://<service URL host>/accounts/google/login/callback/`. If the OAuth consent screen is
   in "Testing" mode, add every demo Google account as a test user.
3. **Check it:** open the Service URL, sign in, browse, write a review.

### Redeploy after code changes

`git pull`, then `gcloud run deploy cville-eats --source . --region us-east4`. This keeps the
environment variables, secrets and Cloud SQL connection from the previous deploy.

### Demo day and troubleshooting

- Keep one instance warm so the first page loads fast:
  `gcloud run services update cville-eats --region us-east4 --min-instances 1`
  (set it back to `0` afterwards, since a warm instance is billed).
- Logs: `gcloud run services logs read cville-eats --region us-east4 --limit 50`
- `ERROR 1370 … execute command denied … sp_ban_user`: the app account lost its procedure
  permissions (happens if `02_advanced_sql.sql` is re-run). As root, re-run the three
  `GRANT EXECUTE ON PROCEDURE restaurant_reviews.<procedure> TO 'cville_app_role';` lines.
- `DisallowedHost` or `CSRF verification failed`: check `DJANGO_ALLOWED_HOSTS` and
  `DJANGO_CSRF_TRUSTED_ORIGINS` (after-deploy step 1).
