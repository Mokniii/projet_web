# Gestion des Rendez-vous d'un Cabinet Médical (ESPRIT - 3A27)

Application web de gestion des rendez-vous d'un cabinet médical développée avec le Framework **Django 5.2**, couvrant les parties **I à V** de l'étude de cas (Modèles, Base de données, Back-Office Admin, Front-Office Vues & Gabarits, Vues Génériques & Formulaires).

---

## 🏗️ Architecture et Modèles Métier

### Applications
- **AccountApp** : Gestion des comptes et profils utilisateurs
  - `User` : Modèle personnalisé héritant de `AbstractUser`.
  - `Doctor` : Hérite de `User` (héritage multi-tables), `license_number` (6 caractères uniques), `phone` (8 chiffres), relation ManyToMany vers `Specialty`, et `get_absolute_url()`.
  - `Patient` : Hérite de `User` (héritage multi-tables), `national_id` (CIN 8 chiffres uniques), `phone` (8 chiffres), et `birth_date` (validateur de date antérieure à aujourd'hui).
  - `Specialty` : Spécialités médicales (`name`).
- **AppointmentApp** : Gestion des rendez-vous médicaux
  - `Appointment` : Entité reliant un `Doctor` et un `Patient`.
    - `appointment_date` : Validée dans `clean()` pour être postérieure à la date et heure actuelles.
    - `status` : Choix textuels (`PENDING` [En attente], `CONFIRMED` [Confirmé], `CANCELLED` [Annulé]).
    - `prescription` : Fichier PDF scanné (`upload_to='prescriptions/'`, validateur `.pdf`).
    - `duration_minutes` : Durée en minutes (par défaut 30).
    - Contrainte d'unicité : un médecin ne peut pas avoir deux rendez-vous à la même date/heure (`UniqueConstraint`).
    - `get_absolute_url()` vers `appointment_detail`.

---

## 🖥️ Front-Office : Vues, URLs, Gabarits et Formulaires (Parties IV & V)

### 1. `AccountApp` (`AccountApp/urls.py` inclus sur `/`)
- `home` (`/`) : Page d'accueil du cabinet médical avec accès rapide aux sections.
- `bonjour` (`/bonjour/<str:classe>/`) : Vue fonction retournant `HttpResponse("Bonjour <classe>")`.
- `list_medecins` (`/medecins/`) : `ListMedecin` (`ListView`) trié par `username`, affichant les spécialités de chaque médecin.
- `detail_medecin` (`/medecins/<int:doctor_id>/`) : `DetailMedecin` affichant les informations du médecin, ses spécialités et ses rendez-vous avec les patients (lève `Http404` si inexistant).
- `list_patients` (`/patients/`) : `ListPatient` (`ListView`) affichant les patients avec les liens « Mes rendez-vous » et « Prendre un RDV ».
- `mes_rdv` (`/patients/<int:patient_id>/rdv/`) : `MesRdv` listant les rendez-vous d'un patient triés par `appointment_date` (lève `Http404` si patient inexistant).
- `update_rdv` (`/patients/<int:patient_id>/rdv/<int:pk>/modifier/`) : `UpdateRdv` (`UpdateView`) avec `AppointmentUpdateForm` (`appointment_date`, `reason`), restreint aux rendez-vous au statut `PENDING`.
- `cancel_rdv` (`/patients/<int:patient_id>/rdv/<int:rdv_id>/annuler/`) : Vue POST (`{% csrf_token %}`) passant le statut à `CANCELLED` (bouton « Annuler » désactivé ensuite).
- `delete_rdv` (`/patients/<int:patient_id>/rdv/<int:pk>/supprimer/`) : `DeleteRdv` (`DeleteView`) avec page de confirmation et redirection vers `list_patients`.

### 2. `AppointmentApp` (`AppointmentApp/urls.py` inclus sur `/rdv/`)
- `appointment_list` (`/rdv/`) : `AppointmentListView` (`ListView`) listant tous les rendez-vous.
- `appointment_detail` (`/rdv/detail/<int:pk>/`) : `AppointmentDetailView` (`DetailView`) affichant les détails d'un rendez-vous et le lien de téléchargement de l'ordonnance.
- `prendre_rdv` (`/rdv/<int:patient_id>/nouveau/`) : `PrendreRdv` (`CreateView`) utilisant `AppointmentForm` (`doctor`, `appointment_date`, `reason`), associant automatiquement `form.instance.patient` et le statut `PENDING`.
- `detail_rdv` (`/rdv/<int:patient_id>/<int:rdv_id>/`) : `DetailRdv` affichant les détails du rendez-vous d'un patient et son ordonnance (ou « Aucune ordonnance »), avec `Http404` si inexistant ou n'appartenant pas au patient.
- `rdv_by_status` (`/rdv/rendez-vous/<status>/`) : Route regex `re_path(r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$", ...)` filtrant les rendez-vous par statut.

### 3. Gabarits & Fichiers Statiques
- `templates/base.html` & `templates/includes/header.html` : Héritage de gabarits et inclusion d'en-tête.
- `static/css/style.css` : Feuille de style chargée via `{% load static %}`.

---

## 🛠️ Dashboard Django Admin (Partie III)

- **AccountApp** : `SpecialtyAdmin`, `DoctorAdmin` (`filter_horizontal`, `license_number` en lecture seule après création), `PatientAdmin` (`AppointmentInline`, `national_id` en lecture seule après création), `CustomUserAdmin` (`add_fieldsets`).
- **AppointmentApp** : `AppointmentAdmin` (`DateRangeFilter`, `autocomplete_fields`, `fieldsets`, actions en masse pour confirmer ou annuler les rendez-vous).

### Comptes et Permissions initialisés (`seed_data`)
- **Superutilisateur** : `admin` / `admin`
- **Groupe `Secrétaires`** : permissions `view`, `add`, `change` sur `Appointment` et `view` sur `Doctor`, `Patient`, `Specialty` (pas de `delete`).
- **Compte Staff** : `secretaire1` / `secretaire123`

---

## 🚀 Installation et Lancement

1. **Activer l'environnement virtuel** :
   ```bash
   .\.venv\Scripts\activate
   ```

2. **Appliquer les migrations** :
   ```bash
   python manage.py migrate
   ```

3. **(Optionnel) Réinitialiser / charger les données de test** :
   ```bash
   python manage.py seed_data
   ```

4. **Lancer les tests unitaires (18 tests)** :
   ```bash
   python manage.py test
   ```

5. **Démarrer le serveur local** :
   ```bash
   python manage.py runserver
   ```
   - Front-Office : [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - Back-Office Admin : [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
