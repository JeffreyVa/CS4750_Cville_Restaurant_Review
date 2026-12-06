<!-- We used Claude to help up write this README file to make sure that other people will 
be able to run our project. I asked it to come up with a list of prerequisites and required
steps that they would need to complete to run this project successfully. Afterwards, I 
verified and edited the output by making sure that these steps work to set up the environment
and all that people would need to run this. It is correct that these are all steps that a 
new member of the team would need to do to make everything run right because these are also
steps we had to take when setting up.-->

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
