# Retro Movie Shop

A Django website that shows movies and TV shows from TMDb.

## Setup

1. Clone the project:

```
git clone https://github.com/SwagLck/RetroMoviesShop.git
cd RetroMoviesShop
```

2. Create and activate a virtual environment:

```
python -m venv .venv
.venv\Scripts\activate
```

If `python` is not found, use `py -m venv .venv` instead.

If PowerShell says "running scripts is disabled", run this once and try again:

```
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

The virtual environment must be activated every time you open a new terminal (the prompt starts with `(.venv)`).

3. Install the packages:

```
pip install -r requirements.txt
```

4. Create an account at https://www.themoviedb.org, then go to Settings > API and copy the API Read Access Token.

5. Create a file `.env` inside the `demo` folder (next to `manage.py`):

```
TMDB_TOKEN=(here goes the token)
PAYPAL_CLIENT_ID=(PayPal sandbox Client ID)
PAYPAL_CLIENT_SECRET=(PayPal sandbox Secret)
```

The PayPal keys are needed only for paying for orders. To get them:

- Log in at https://developer.paypal.com (any PayPal account, or sign up for free).
- Open **Apps & Credentials**, switch to **Sandbox**, click **Create App** (type **Merchant**) and copy the **Client ID** and **Secret**.
- To pay on the PayPal page, use the **Personal** test account from **Testing Tools > Sandbox Accounts** (**... > View/Edit account** shows its email and password). No real money is charged.

6. Set up the database and import the data:

```
cd demo
python manage.py migrate
python manage.py import_tmdb
```

7. Create an administrator account (needed for the Admin panel):

```
python manage.py createsuperuser
```

8. Start the server:

```
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Admin panel

Log in with the administrator account and open "Admin panel" from the side menu. There you can:

- edit and delete movies (movies are added by `import_tmdb`)
- add and delete genres

People (cast and crew), languages and subtitles are managed in the Django admin at http://127.0.0.1:8000/admin/. Once they exist, they can be assigned to a movie on its edit page.

To make a user a moderator, open **Klientai** in the Django admin, select the user and run the action **Paskirti moderatoriumi**.

## Project structure

The code follows the system architecture diagram (packages Langai, Valdikliai, Modeliai):

- `demo/MovieWebsite/langai/<posistemė>/` – windows (templates) and external interfaces (PayPal, TMDb, timer), grouped by subsystem. A window that appears in several subsystems is one template in `naudotojo_posisteme/`; the copies in other subsystems extend it, and the controller picks the copy by role (guest – Filmų turinio, moderator – Moderatoriaus, others – Naudotojo).
- `demo/MovieWebsite/valdikliai/` – one file per controller (`filmu_pateikties_valdiklis.py`, `atsiliepimo_valdiklis.py`, ...).
- `demo/MovieWebsite/modeliai/` – one file per entity (`filmas.py`, `klientas.py`, ...).

## Database schema

Tables and columns follow the entity class diagram (Lithuanian names, e.g. `filmas.pavadinimas`, `uzsakymas.fk_klientasid_naudotojas`). The user model is `MovieWebsite.Naudotojas` (table `naudotojas`); `klientas`, `moderatorius` and `administratorius` extend it.

**Upgrading an old database:** the migrations were recreated from scratch, so an existing database cannot be migrated. Delete it and set it up again:

- SQLite: delete `demo/db.sqlite3`.
- Neon/Postgres: in the Neon console create a new database (or run `DROP SCHEMA public CASCADE; CREATE SCHEMA public;`).

Then run steps 6 and 7 again (`migrate`, `import_tmdb`, `createsuperuser`).

## After pulling new changes

If someone changed the models, update your database:

```
cd demo
python manage.py migrate
```

Errors like `no such table` or `no such column` usually mean this step was skipped.